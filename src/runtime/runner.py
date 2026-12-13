"""Episode 主循环。

与上游 `main.py` 的关键差异（都是课程要求）：
- 首个可解析的 `Answer:` 立即结束，不再拿标准答案判断对错、也不回 "Your answer is incorrect"。
- 12 轮交互用尽后，追加**一次**只能回答、不能执行工具的最终轮；
  工具尝试预算（含 blocked）用尽时同样立即进最终轮，不再留在交互轮。
- 工具调用由 observer 计数并在超限时拦截，不靠数代码文本。
- 标准答案从不进入 messages、不进入 feedback、不写入在线记录。
"""

from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path
from typing import Any

from ..feedback.dispatcher import build_feedback
from ..records.writer import EpisodeWriter
from .budget import Budget
from .config import CourseConfig, repo_root, safe_slug, sha256_text
from .observer import ToolObserver
from .repl import BlockExecutor
from .tasks import action_mode, get_task


def _iso(ts: float) -> str:
    """本地时区 ISO 时间戳（与 manifest.started_at 同格式）。"""
    return time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime(ts))


def _git_head() -> str:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=str(repo_root()),
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        return out.stdout.strip() or "unknown"
    except Exception:  # noqa: BLE001
        return "unknown"


def _runtime_commit() -> str:
    """Use an explicit immutable source identity for submitted HPC jobs."""
    import os
    return os.environ.get("TEAM_COMMIT_OVERRIDE") or _git_head()


def _count_tokens(backend: Any, messages: list[dict[str, str]]) -> int:
    fn = getattr(backend, "count_tokens", None)
    if callable(fn):
        return int(fn(messages))
    # 没有 tokenizer 的假后端：按字符粗估，只影响 budget 分配，不影响真实统计
    return sum(len(m.get("content", "")) for m in messages) // 4


def build_system_prompt(task: Any, cfg: CourseConfig) -> str:
    return task.get_prompt(action_mode()) + cfg.initial_contract


def feedback_settings(cfg: CourseConfig) -> dict[str, Any]:
    limits = cfg.limits
    return {
        "feedback_characters": limits.feedback_characters,
        "truncation_marker": cfg.truncation_marker,
        "full_trace_format": cfg.full_trace_format,
        "stop_text": cfg.stop_text,
    }


def _feedback_config(
    cfg: CourseConfig, condition: str, method_config: dict[str, Any] | None
) -> tuple[dict[str, Any], dict[str, Any]]:
    settings = feedback_settings(cfg)
    course_sha = cfg.hashes.get("runtime_settings.json")
    if condition in {"A", "B"}:
        if method_config is not None:
            raise ValueError("Method configuration applies to conditions C, D and E")
        return settings, {"config_sha256": course_sha}

    if condition not in {"C", "D", "E"}:
        raise ValueError(f"Unknown condition: {condition}")
    if not isinstance(method_config, dict) or method_config.keys() != {"min_match_chars"}:
        raise ValueError("C/D/E require a method configuration containing only min_match_chars")
    threshold = method_config["min_match_chars"]
    if type(threshold) is not int or threshold < 1:
        raise ValueError("min_match_chars must be a positive integer")

    settings["min_match_chars"] = threshold
    provenance = {
        "condition": condition,
        "course_runtime_sha256": course_sha,
        "method_config": {"min_match_chars": threshold},
    }
    config_sha = sha256_text(json.dumps(provenance, sort_keys=True, separators=(",", ":")))
    return settings, {"config_sha256": config_sha, "method_config": provenance["method_config"]}


def run_episode(
    *,
    task_id: str,
    condition: str,
    cfg: CourseConfig,
    backend: Any,
    runs_root: Path | str,
    split: str = "DEV",
    seed: int | None = None,
    run_id: str | None = None,
    method_config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    condition = condition.upper()
    settings, feedback_config = _feedback_config(cfg, condition, method_config)
    limits = cfg.limits
    seed = int(seed if seed is not None else cfg.model["seed"])
    run_id = run_id or f"{split}-{condition}-{safe_slug(task_id)}-s{seed}"

    task = get_task(task_id)
    messages: list[dict[str, str]] = [
        {"role": "system", "content": build_system_prompt(task, cfg)}
    ]

    observer = ToolObserver(
        task._ns,
        list(task.tools),
        per_action_limit=limits.tool_attempts_per_action,
        per_task_limit=limits.tool_attempts_per_task,
    )
    observer.install()
    repl = BlockExecutor(task._ns, limits.action_seconds)
    budget = Budget(limits)

    # 时间口径：180s 是任务截止（budget.deadline）；185s 只是含停止/同步/落盘的
    # 工程检查线。这两个时刻必须分别可查，不能只留一个 wall_seconds。
    task_started_wall = time.time()
    task_deadline_wall = task_started_wall + limits.task_seconds
    last_generation: dict[str, Any] | None = None

    def _mark_generation(gen: Any) -> None:
        nonlocal last_generation
        last_generation = {
            "stopped_at": time.time(),
            "task_seconds": time.monotonic() - budget.started_at,
            "finish_reason": gen.finish_reason,
        }

    manifest = {
        "run_id": run_id,
        "split": split,
        "condition": condition,
        "seed": seed,
        "task_id": task_id,
        "tasks": [task_id],
        "model": cfg.model,
        "backend": getattr(backend, "name", type(backend).__name__),
        "upstream_commit": cfg.code_commit,
        "team_commit": _runtime_commit(),
        "course_hashes": cfg.hashes,
        **feedback_config,
        "limits": {
            "interaction_turns": limits.interaction_turns,
            "tokens_per_interaction": limits.tokens_per_interaction,
            "final_answer_tokens": limits.final_answer_tokens,
            "total_generated_tokens": limits.total_generated_tokens,
            "context_tokens": limits.context_tokens,
            "tool_attempts_per_action": limits.tool_attempts_per_action,
            "tool_attempts_per_task": limits.tool_attempts_per_task,
            "task_seconds": limits.task_seconds,
            "action_seconds": limits.action_seconds,
            "feedback_characters": limits.feedback_characters,
        },
        "stop_text": cfg.stop_text,
    }

    writer = EpisodeWriter(
        Path(runs_root),
        run_id=run_id,
        slug=safe_slug(f"{task_id}__{run_id}"),
        split=split,
        condition=condition,
        manifest=manifest,
    )
    writer.open()

    total_input_tokens = 0
    total_output_tokens = 0
    model_calls = 0
    termination: str | None = None
    final_answer: str | None = None
    turn_index = 0
    # 课程附件 §2：工具预算耗尽后立即进入最终回答轮。预算按“调用尝试”计
    # （含 blocked，与 observer 的 task_attempts 口径一致），不是只数执行次数。
    tool_budget_exhausted = False

    def _record_turn(
        *,
        snapshot: list[dict[str, str]],
        gen: Any,
        parsed: dict[str, Any],
        max_new_tokens: int,
        action: str | None,
        events: list[dict[str, Any]],
        python_output: str | None,
        feedback_text: str | None,
        feedback_metadata: dict[str, Any] | None,
        is_final: bool,
        produced_answer: bool = False,
        exec_seconds: float = 0.0,
    ) -> None:
        """写一行 turns.jsonl。

        字段名与 `docs/interfaces.md` §3 及 C 的 `turns_reader.REQUIRED_TURN_FIELDS` 对齐：
        `raw_model_text` / `events` / `feedback` / `produced_final_answer` / `is_final_answer_turn`。
        两个“最终回答”概念分开记：交互轮直接给出 Answer 时 `produced_final_answer=True`
        且 `is_final_answer_turn=False`（仍受 384 限制）；预算耗尽后追加的仅回答轮
        `is_final_answer_turn=True`（受 128 限制）。
        """
        nonlocal total_input_tokens, total_output_tokens, model_calls
        total_input_tokens += int(gen.prompt_tokens)
        total_output_tokens += int(gen.completion_tokens)
        model_calls += 1
        elapsed = round(float(gen.elapsed_seconds) + exec_seconds, 6)
        writer.write_turn(
            {
                # turn_index 由 EpisodeWriter 统一编号（1 起、逐行递增），这里不要覆盖。
                "is_final_answer_turn": is_final,
                "produced_final_answer": produced_answer,
                "messages": snapshot,
                "generation_settings": {
                    "max_new_tokens": max_new_tokens,
                    "do_sample": False,
                    "enable_thinking": False,
                    "stop_text": cfg.stop_text,
                    "is_final_turn": is_final,
                },
                "raw_model_text": gen.text,
                "parsed": parsed,
                "parsed_action": parsed,
                "action": action,
                "events": events,
                "python_output": python_output,
                "feedback": feedback_text,
                "feedback_metadata": feedback_metadata,
                "input_tokens": int(gen.prompt_tokens),
                "output_tokens": int(gen.completion_tokens),
                # elapsed_seconds 含本轮代码块执行；generation_seconds 只是模型生成耗时。
                "elapsed_seconds": elapsed,
                "wall_seconds": elapsed,
                "generation_seconds": round(float(gen.elapsed_seconds), 6),
                "finish_reason": gen.finish_reason,
                "cut_by_deadline": gen.finish_reason == "deadline",
                "generation_stopped_at": (
                    _iso(last_generation["stopped_at"]) if last_generation else None
                ),
                "generation_stopped_task_seconds": (
                    round(last_generation["task_seconds"], 3) if last_generation else None
                ),
                "budget": budget.snapshot(),
            }
        )

    # ---------- 交互轮 ----------
    while True:
        if budget.task_expired:
            termination = "task_timeout"
            break
        if observer.task_attempts >= limits.tool_attempts_per_task:
            # 工具尝试预算（含 blocked）已用尽：当前动作块已完成、反馈已落盘，
            # 从这里起不再发起任何交互轮调用，下一次模型调用就是预留最终轮。
            # 硬时间截止优先级更高（上面已检查）；这里即使轮次还有剩也不继续。
            tool_budget_exhausted = True
            break
        if not budget.can_start_turn():
            break

        snapshot = [dict(m) for m in messages]
        prompt_tokens = _count_tokens(backend, messages)
        alloc = budget.allocate(prompt_tokens=prompt_tokens)
        if alloc.max_new_tokens <= 0:
            # 交互轮分不到生成预算（生成预算只剩为最终轮预留的 128，或上下文已满）：
            # 不在这里判 token_budget_exhausted，而是跳出循环、带着预留预算进最终轮
            # （课程附件 §2：交互轮始终为最终答案预留 128 token）。
            break

        gen = backend.generate(
            messages, max_new_tokens=alloc.max_new_tokens, deadline=budget.deadline
        )
        _mark_generation(gen)
        budget.charge(completion_tokens=gen.completion_tokens)
        parsed = task.parse_generation(gen.text)
        turn_index += 1

        if parsed["type"] == "answer":
            final_answer = parsed["content"]
            termination = "answer"
            _record_turn(
                snapshot=snapshot,
                gen=gen,
                parsed=parsed,
                max_new_tokens=alloc.max_new_tokens,
                action=None,
                events=[],
                python_output=None,
                feedback_text=None,
                feedback_metadata=None,
                is_final=False,
                produced_answer=True,
            )
            break

        if budget.task_expired:
            # 生成在 180 秒截止时被截断（或刚好到点）：照常落盘这一轮，
            # 但不执行动作、不进最终轮——附件 §2 要求到点就结束任务。
            _record_turn(
                snapshot=snapshot,
                gen=gen,
                parsed=parsed,
                max_new_tokens=alloc.max_new_tokens,
                action=None,
                events=[],
                python_output=None,
                feedback_text=None,
                feedback_metadata={"note": "generation_cut_by_task_timeout"},
                is_final=False,
            )
            termination = "task_timeout"
            break

        if parsed["type"] == "action":
            observer.start_block(turn_index)
            # 代码块上限 15s，但也不能越过任务 180s 截止：用剩余时间钳制。
            exec_timeout = min(limits.action_seconds, budget.seconds_remaining())
            result = repl.run(parsed["content"], timeout_seconds=exec_timeout)
            events = observer.snapshot()
            fb = build_feedback(
                python_output=result["stdout"],
                events=events,
                condition=condition,
                settings=settings,
            )
            messages.append({"role": "assistant", "content": gen.text})
            messages.append({"role": "user", "content": fb["text"]})
            _record_turn(
                snapshot=snapshot,
                gen=gen,
                parsed=parsed,
                max_new_tokens=alloc.max_new_tokens,
                action=parsed["content"],
                events=events,
                python_output=result["stdout"],
                feedback_text=fb["text"],
                feedback_metadata=fb["metadata"],
                is_final=False,
                exec_seconds=result["elapsed_seconds"],
            )
            if result["timed_out"]:
                # 块超时可能有两个来源：真的超过 15s 块上限，或被 180s 任务截止钳制。
                termination = (
                    "task_timeout"
                    if exec_timeout < limits.action_seconds
                    else "action_timeout"
                )
                break
            continue

        # invalid：不执行任何东西，把提示原样送回
        messages.append({"role": "assistant", "content": gen.text})
        messages.append({"role": "user", "content": parsed["content"]})
        _record_turn(
            snapshot=snapshot,
            gen=gen,
            parsed=parsed,
            max_new_tokens=alloc.max_new_tokens,
            action=None,
            events=[],
            python_output=None,
            feedback_text=parsed["content"],
            feedback_metadata={"note": "invalid_generation"},
            is_final=False,
        )

    # ---------- 最终轮（仅当交互阶段结束时还没有 termination：工具预算/轮次/token/上下文耗尽） ----------
    if termination is None:
        if budget.task_expired:
            # 时间上限在最后一轮执行后到期：时间耗尽不允许再请求模型。
            termination = "task_timeout"
        else:
            if tool_budget_exhausted:
                # 附件 §2 的转换触发器：工具尝试预算耗尽（可能轮次还剩）。
                exhausted_by = "tool_budget"
            else:
                exhausted_by = "turns" if budget.turns_left == 0 else "tokens"
            messages.append({"role": "user", "content": cfg.final_answer_request})
            snapshot = [dict(m) for m in messages]
            prompt_tokens = _count_tokens(backend, messages)
            alloc = budget.allocate(prompt_tokens=prompt_tokens, is_final=True)

            if alloc.max_new_tokens > 0:
                gen = backend.generate(
                    messages, max_new_tokens=alloc.max_new_tokens, deadline=budget.deadline
                )
                _mark_generation(gen)
                budget.charge(completion_tokens=gen.completion_tokens, is_final=True)
                parsed = task.parse_generation(gen.text)
                if parsed["type"] == "answer":
                    final_answer = parsed["content"]
                    termination = f"final_answer_after_{exhausted_by}_exhausted"
                elif budget.task_expired:
                    # 最终轮生成被 180 秒截止截断，没来得及写出可解析答案。
                    termination = "task_timeout"
                else:
                    termination = f"no_answer_after_{exhausted_by}_exhausted"
                _record_turn(
                    snapshot=snapshot,
                    gen=gen,
                    parsed=parsed,
                    max_new_tokens=alloc.max_new_tokens,
                    action=None,
                    events=[],
                    python_output=None,
                    feedback_text=None,
                    feedback_metadata={"note": "final_answer_only_turn"},
                    is_final=True,
                    produced_answer=parsed["type"] == "answer",
                )
            else:
                # 上下文/生成预算真的耗尽到连 128 的最终轮都放不下。
                termination = f"no_answer_after_{exhausted_by}_exhausted"

    if final_answer is not None:
        status = "completed"
    elif termination == "task_timeout":
        status = "timeout"
    else:
        status = "no_answer"

    episode = {
        "run_id": run_id,
        "synthetic": False,
        "task_id": task_id,
        "split": split,
        "condition": condition,
        "status": status,
        "termination_reason": termination,
        "final_answer": final_answer,
        "input_tokens": total_input_tokens,
        "output_tokens": total_output_tokens,
        "model_calls": model_calls,
        "tool_attempts_executed": observer.executed,
        "tool_attempts_blocked": observer.blocked,
        **feedback_config,
        # C 的审计要求每份正式记录自带版本三元组，不只靠 manifest：
        # 代码提交与模型 revision 逐条核对，缺任一项即 FAIL。
        "code_commit": _runtime_commit(),
        "model_revision": cfg.model["revision"],
    }
    written_wall = time.time()
    written_task_seconds = time.monotonic() - budget.started_at
    timings = {
        "task_started_at": _iso(task_started_wall),
        "task_deadline_at": _iso(task_deadline_wall),
        "task_seconds_limit": limits.task_seconds,
        # 最后一次生成停止（模型侧结束，含被 180s 截止截断的情况）
        "generation_stopped_at": (
            _iso(last_generation["stopped_at"]) if last_generation else None
        ),
        "generation_stopped_task_seconds": (
            round(last_generation["task_seconds"], 3) if last_generation else None
        ),
        "last_generation_finish_reason": (
            last_generation["finish_reason"] if last_generation else None
        ),
        # 最终落盘（本次记录写完的时刻）
        "episode_written_at": _iso(written_wall),
        "episode_written_task_seconds": round(written_task_seconds, 3),
        "post_generation_seconds": (
            round(written_wall - last_generation["stopped_at"], 3) if last_generation else None
        ),
        # 超过课程 180s 的部分；工程检查要求 <= 5s（即总墙钟 <= 185s）
        "deadline_overrun_seconds": round(
            max(0.0, written_task_seconds - limits.task_seconds), 3
        ),
        "deadline_exceeded": written_task_seconds > limits.task_seconds,
    }
    episode_path = writer.close(episode, timings=timings, written_at=written_wall)

    return {
        "episode": episode,
        "episode_path": str(episode_path),
        "turns_path": str(writer.turns_path),
        "messages": messages,
    }


def _record_platform_error(
    *,
    runs_root: str,
    split: str,
    condition: str,
    task_id: str,
    run_id: str,
    exc: BaseException,
    cfg: CourseConfig,
    method_config: dict[str, Any] | None,
) -> Path:
    """单题平台异常也要落一条 episode，否则 C 汇总时数量对不上且看不出原因。"""
    from ..records.writer import EpisodeWriter

    _, feedback_config = _feedback_config(cfg, condition, method_config)
    writer = EpisodeWriter(
        Path(runs_root),
        run_id=run_id,
        slug=safe_slug(f"{task_id}__{run_id}"),
        split=split,
        condition=condition,
        manifest={
            "run_id": run_id,
            "split": split,
            "condition": condition,
            "task_id": task_id,
            "tasks": [task_id],
            "model": cfg.model,
            "upstream_commit": cfg.code_commit,
            "team_commit": _runtime_commit(),
            "course_hashes": cfg.hashes,
            **feedback_config,
            "aborted": True,
        },
    )
    writer.open()
    return writer.close(
        {
            "run_id": run_id,
            "synthetic": False,
            "task_id": task_id,
            "split": split,
            "condition": condition,
            "status": "error",
            "termination_reason": "platform_error",
            "final_answer": None,
            "input_tokens": 0,
            "output_tokens": 0,
            "model_calls": 0,
            "tool_attempts_executed": 0,
            "tool_attempts_blocked": 0,
            **feedback_config,
            "code_commit": _git_head(),
            "model_revision": cfg.model["revision"],
            "error": f"{type(exc).__name__}: {exc}",
        }
    )


def main(argv: list[str] | None = None) -> int:
    import argparse
    import os

    from .backend import TransformersBackend
    from .config import load_course_config

    ap = argparse.ArgumentParser(description="跑一个 condition 下的若干 episode")
    ap.add_argument("--task", action="append", help="task_id，可重复；不给则按 --split 取全部")
    ap.add_argument("--split", default="DEV")
    ap.add_argument("--condition", type=str.upper, choices=("A", "B", "C", "D", "E"), default="A")
    ap.add_argument("--method-config", type=Path, help="C/D/E method configuration JSON file")
    ap.add_argument("--model-dir", default=os.environ.get("MODEL_DIR", os.path.expanduser("~/models/Qwen3.5-4B")))
    ap.add_argument("--runs-root", default="runs/dev_baselines")
    ap.add_argument("--limit", type=int, default=0, help="只跑前 N 个任务（pilot 用）")
    args = ap.parse_args(argv)

    cfg = load_course_config()
    try:
        method_config = (
            json.loads(args.method_config.read_text(encoding="utf-8"))
            if args.method_config is not None else None
        )
        _feedback_config(cfg, args.condition, method_config)
    except (OSError, ValueError) as exc:
        ap.error(str(exc))
    tasks = args.task or cfg.task_ids(args.split)
    if args.limit:
        tasks = tasks[: args.limit]

    backend = TransformersBackend(
        args.model_dir,
        class_name=cfg.load_class_name(),
        dtype=cfg.model["dtype"],
        eos_token_ids=list(cfg.model["eos_token_ids"]),
        stop_text=cfg.stop_text,
    )

    failures = 0
    for i, task_id in enumerate(tasks, 1):
        print(f"[{i}/{len(tasks)}] {args.condition} :: {task_id}", flush=True)
        run_id = f"{args.split}-{args.condition}-{safe_slug(task_id)}-s{int(cfg.model['seed'])}"
        try:
            result = run_episode(
                task_id=task_id,
                condition=args.condition,
                cfg=cfg,
                backend=backend,
                runs_root=args.runs_root,
                split=args.split,
                run_id=run_id,
                method_config=method_config,
            )
        except BaseException as exc:  # noqa: BLE001 - 单题失败不能停掉整批
            failures += 1
            import traceback

            traceback.print_exc()
            path = _record_platform_error(
                runs_root=args.runs_root,
                split=args.split,
                condition=args.condition,
                task_id=task_id,
                run_id=run_id,
                exc=exc,
                cfg=cfg,
                method_config=method_config,
            )
            print(f"    !! platform_error -> {path}", flush=True)
            continue

        ep = result["episode"]
        print(
            f"    -> {ep['status']} / {ep['termination_reason']} "
            f"calls={ep['model_calls']} tools={ep['tool_attempts_executed']} "
            f"blocked={ep['tool_attempts_blocked']} answer={ep['final_answer']!r}",
            flush=True,
        )
        print("    " + json.dumps(ep, ensure_ascii=False), flush=True)

    if failures:
        print(f"platform_errors={failures}/{len(tasks)}", flush=True)

    peak = backend.peak_memory_gb()
    if peak is not None:
        print(f"peak_gpu_mem_gb={peak}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
