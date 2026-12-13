# Paired case analysis: observed behavior and limits

Six cases include the only success discordance in C/B, the only discordance in C/D, a cost increase, a cost reduction, a shared failure and a matched-success control. They are post-EVAL explanatory selections; all 27 tasks remain in every denominator. Snippets below are prefixes of original records, not reconstructed predictions. No reference-answer values are used.


## 1. message_decoder/length_based_decoding_puzzle — C vs B

**Observed category:** Behavioral change; increased interaction cost.

C succeeds only after 13 calls, while B terminates with an incorrect answer after 3. This is not evidence of input-token savings on this task.

C/target success: True/False; input tokens 14883/2405; calls 13/3. First aligned action difference: 2.


**C · turn 1 tool-return excerpt:**

```text
hijkl
```

**Visible-feedback excerpt (prefix):**

```text
Python output:
Out[1]: 'hijkl'


Tool execution trace (actual calls, in execution order):
[1] convert_hex_to_ascii args=646566 kwargs= [ok] -> def
[2] convert_hex_to_ascii args=6a6b6c6d kwargs= [ok] -> jklm
[3] convert_hex_to_ascii args=68696a6b6c kwargs= [ok] -> hijkl
```


**B · turn 1 tool-return excerpt:**

```text
hijkl
```

**Visible-feedback excerpt (prefix):**

```text
Tool execution trace (actual calls, in execution order):
[1] convert_hex_to_ascii args=646566 kwargs= [ok] -> def
[2] convert_hex_to_ascii args=6a6b6c6d kwargs= [ok] -> jklm
[3] convert_hex_to_ascii args=68696a6b6c kwargs= [ok] -> hijkl

Python output:
Out[1]: 'hijkl'

```


**C · turn 2 action excerpt:**

```python
caesar_decode('hijkl', 6)
caesar_decode('jklm', 6)
caesar_decode('hijkl', 6)

```


**B · turn 2 action excerpt:**

```python
string_length('hijkl')
string_length('jklm')
string_length('hijkl')

```


Full evidence: `runs/eval/eval_freeze_v1_20261130_020552/EVAL/C/message_decoder_length_based_decoding_puzzle_EVAL-C-message_decoder_length_based_decoding_puzzle-s4051/turns.jsonl` and `runs/eval/eval_freeze_v1_20261130_020552/EVAL/B/message_decoder_length_based_decoding_puzzle_EVAL-B-message_decoder_length_based_decoding_puzzle-s4051/turns.jsonl`. The offline replay in `report/demo/index.html` shows all turns and full feedback for these records.


## 2. travel_itinerary_planning/grand_tour_vacation — C vs D

**Observed category:** Behavioral change; invalid arguments and information use.

Turn 1 tool-call code is identical. C omits trace event 4 (768 vs 992 visible characters). Turn 2 changes high rating to high_rating between conditions; both later retry hotel calls. At turn 6 C uses hotel values 95/130/150/120; D previously calls budget_calculator with 110/135/160/120. The trajectory shows code/selection differences and errors, but does not establish that required information was absent or filtering alone caused the wrong answer.

C/target success: False/True; input tokens 13606/16030; calls 7/7. First aligned action difference: 2.


**C · turn 1 tool-return excerpt:**

```text
[{'from_location': '"B"', 'to_location': '"E"', 'date': '2023-12-08', 'price': 470}, {'from_location': '"B"', 'to_location': '"E"', 'date': '2023-12-08', 'price': 946}]
```

**Visible-feedback excerpt (prefix):**

```text
Python output:
Out[1]: 
[{'from_location': '"B"',
  'to_location': '"E"',
  'date': '2023-12-08',
  'price': 470},
 {'from_location': '"B"',
  'to_location': '"E"',
  'date': '2023-12-08',
  'price': 946}]


Tool execution trace (actual calls, in execution order):
[1] find_flights args=E, C, 2023-12
```


**D · turn 1 tool-return excerpt:**

```text
[{'from_location': '"B"', 'to_location': '"E"', 'date': '2023-12-08', 'price': 470}, {'from_location': '"B"', 'to_location': '"E"', 'date': '2023-12-08', 'price': 946}]
```

**Visible-feedback excerpt (prefix):**

```text
Python output:
Out[1]: 
[{'from_location': '"B"',
  'to_location': '"E"',
  'date': '2023-12-08',
  'price': 470},
 {'from_location': '"B"',
  'to_location': '"E"',
  'date': '2023-12-08',
  'price': 946}]


Tool execution trace (actual calls, in execution order):
[1] find_flights args=E, C, 2023-12
```


**C · turn 2 action excerpt:**

```python
book_hotel("C", "high rating")
book_hotel("D", "high rating")
book_hotel("B", "high rating")
book_hotel("E", "high rating")

```


**D · turn 2 action excerpt:**

```python
book_hotel("C", "high_rating")
book_hotel("D", "high_rating")
book_hotel("B", "high_rating")
book_hotel("E", "high_rating")

```


Full evidence: `runs/eval/eval_freeze_v1_20261130_020552/EVAL/C/travel_itinerary_planning_grand_tour_vacation_EVAL-C-travel_itinerary_planning_grand_tour_vacation-s4051/turns.jsonl` and `runs/eval/eval_freeze_v1_20261130_020552/EVAL/D/travel_itinerary_planning_grand_tour_vacation_EVAL-D-travel_itinerary_planning_grand_tour_vacation-s4051/turns.jsonl`. The offline replay in `report/demo/index.html` shows all turns and full feedback for these records.


## 3. travel_itinerary_planning/leisure_and_business_combo — C vs D

**Observed category:** Behavioral change; additional interaction.

Both succeed, but C uses six calls versus five and 1855 extra input tokens. Deduplication need not reduce whole-trajectory cost.

C/target success: True/True; input tokens 10545/8690; calls 6/5. First aligned action difference: 2.


**C · turn 1 tool-return excerpt:**

```text
[{'from_location': '"A"', 'to_location': '"C"', 'date': '2023-08-20', 'price': 250}]
```

**Visible-feedback excerpt (prefix):**

```text
Python output:
Out[1]: 
[{'from_location': '"A"',
  'to_location': '"C"',
  'date': '2023-08-20',
  'price': 250}]


Tool execution trace (actual calls, in execution order):
[1] find_flights args=E, D, 2023-08-15 kwargs= [ok] -> [{'from_location': '"E"', 'to_location': '"D"', 'date': '2023-08-15', '
```


**D · turn 1 tool-return excerpt:**

```text
[{'from_location': '"A"', 'to_location': '"C"', 'date': '2023-08-20', 'price': 250}]
```

**Visible-feedback excerpt (prefix):**

```text
Python output:
Out[1]: 
[{'from_location': '"A"',
  'to_location': '"C"',
  'date': '2023-08-20',
  'price': 250}]


Tool execution trace (actual calls, in execution order):
[1] find_flights args=E, D, 2023-08-15 kwargs= [ok] -> [{'from_location': '"E"', 'to_location': '"D"', 'date': '2023-08-15', '
```


**C · turn 2 action excerpt:**

```python
find_flights("A", "C", "2023-08-20")
book_hotel("D", "wifi", "gym")
book_hotel("A", "pool")
book_hotel("C", "wifi", "gym")

```


**D · turn 2 action excerpt:**

```python
book_hotel("D", "wifi", "gym")
book_hotel("A", "pool")
book_hotel("C", "wifi", "gym")

```


Full evidence: `runs/eval/eval_freeze_v1_20261130_020552/EVAL/C/travel_itinerary_planning_leisure_and_business_combo_EVAL-C-travel_itinerary_planning_leisure_and_business_combo-s4051/turns.jsonl` and `runs/eval/eval_freeze_v1_20261130_020552/EVAL/D/travel_itinerary_planning_leisure_and_business_combo_EVAL-D-travel_itinerary_planning_leisure_and_business_combo-s4051/turns.jsonl`. The offline replay in `report/demo/index.html` shows all turns and full feedback for these records.


## 4. travel_itinerary_planning/last_minute_tokyo_trip — C vs D

**Observed category:** Behavioral change; fewer interactions.

Both succeed; C uses three calls versus four and 1662 fewer input tokens. This local example is consistent with reduced interaction, without proving a general benefit.

C/target success: True/True; input tokens 3345/5007; calls 3/4. First aligned action difference: 2.


**C · turn 1 tool-return excerpt:**

```text
[{'location': '"C"', 'preferences': ['pool'], 'price_per_night': 100, 'rating': 3}, {'location': '"C"', 'preferences': ['wifi'], 'price_per_night': 95, 'rating': 4}, {'location': '"C"', 'preferences': ['wifi', 'gym'], 'price_per_n
```

**Visible-feedback excerpt (prefix):**

```text
Python output:
Out[1]: 
[{'location': '"C"',
  'preferences': ['pool'],
  'price_per_night': 100,
  'rating': 3},
 {'location': '"C"',
  'preferences': ['wifi'],
  'price_per_night': 95,
  'rating': 4},
 {'location': '"C"',
  'preferences': ['wifi', 'gym'],
  'price_per_night': 103,
  'rating': 4},

```


**D · turn 1 tool-return excerpt:**

```text
[{'location': '"C"', 'preferences': ['pool'], 'price_per_night': 100, 'rating': 3}, {'location': '"C"', 'preferences': ['wifi'], 'price_per_night': 95, 'rating': 4}, {'location': '"C"', 'preferences': ['wifi', 'gym'], 'price_per_n
```

**Visible-feedback excerpt (prefix):**

```text
Python output:
Out[1]: 
[{'location': '"C"',
  'preferences': ['pool'],
  'price_per_night': 100,
  'rating': 3},
 {'location': '"C"',
  'preferences': ['wifi'],
  'price_per_night': 95,
  'rating': 4},
 {'location': '"C"',
  'preferences': ['wifi', 'gym'],
  'price_per_night': 103,
  'rating': 4},

```


**C · turn 2 action excerpt:**

```python
min(100, 95, 103, 110)
budget_calculator(580, 95, 3)

```


**D · turn 2 action excerpt:**

```python
min_price = min(100, 95, 103, 110)
total_budget = 580 + min_price * 3
print(total_budget)

```


Full evidence: `runs/eval/eval_freeze_v1_20261130_020552/EVAL/C/travel_itinerary_planning_last_minute_tokyo_trip_EVAL-C-travel_itinerary_planning_last_minute_tokyo_trip-s4051/turns.jsonl` and `runs/eval/eval_freeze_v1_20261130_020552/EVAL/D/travel_itinerary_planning_last_minute_tokyo_trip_EVAL-D-travel_itinerary_planning_last_minute_tokyo_trip-s4051/turns.jsonl`. The offline replay in `report/demo/index.html` shows all turns and full feedback for these records.


## 5. web_browsing/total_price_of_selected_items_1 — C vs D

**Observed category:** Execution-budget failure; mechanism unresolved.

Both conditions exhaust the interaction budget without an answer, with identical 34180 input tokens. No aligned feedback difference is observed. Do not label this a filtering-induced failure.

C/target success: False/False; input tokens 34180/34180; calls 13/13. First aligned action difference: none.


**C · turn 1 tool-return excerpt:**

```text
----------
[Web Page Name: /]
[Viewing page 1 of 2]

Welcome to MagicWand Co.!
Dive into a world where magic meets reality. We specialize in crafting the finest magical artifacts.
- About Us [Clickable '/about']
- Our Products [Cl
```

**Visible-feedback excerpt (prefix):**

```text
Python output:
Out[1]: "----------\n[Web Page Name: /]\n[Viewing page 1 of 2]\n\nWelcome to MagicWand Co.!\nDive into a world where magic meets reality. We specialize in crafting the finest magical artifacts.\n- About Us [Clickable '/about']\n- Our Products [Clickable '/products']\n- Blog [Clickable
```


**D · turn 1 tool-return excerpt:**

```text
----------
[Web Page Name: /]
[Viewing page 1 of 2]

Welcome to MagicWand Co.!
Dive into a world where magic meets reality. We specialize in crafting the finest magical artifacts.
- About Us [Clickable '/about']
- Our Products [Cl
```

**Visible-feedback excerpt (prefix):**

```text
Python output:
Out[1]: "----------\n[Web Page Name: /]\n[Viewing page 1 of 2]\n\nWelcome to MagicWand Co.!\nDive into a world where magic meets reality. We specialize in crafting the finest magical artifacts.\n- About Us [Clickable '/about']\n- Our Products [Clickable '/products']\n- Blog [Clickable
```


Full evidence: `runs/eval/eval_freeze_v1_20261130_020552/EVAL/C/web_browsing_total_price_of_selected_items_1_EVAL-C-web_browsing_total_price_of_selected_items_1-s4051/turns.jsonl` and `runs/eval/eval_freeze_v1_20261130_020552/EVAL/D/web_browsing_total_price_of_selected_items_1_EVAL-D-web_browsing_total_price_of_selected_items_1-s4051/turns.jsonl`. The offline replay in `report/demo/index.html` shows all turns and full feedback for these records.


## 6. message_decoder/shortest_caesar_decoded_message — C vs D

**Observed category:** Matched control; no observed feedback difference.

Both succeed with six calls and 6949 input tokens. No aligned visible-feedback difference is observed. This is not a trigger-effect success story.

C/target success: True/True; input tokens 6949/6949; calls 6/6. First aligned action difference: none.


**C · turn 1 tool-return excerpt:**

```text
hgfhe
```

**Visible-feedback excerpt (prefix):**

```text
Python output:
Out[1]: 'hgfhe'


Tool execution trace (actual calls, in execution order):
[1] convert_hex_to_ascii args=636261 kwargs= [ok] -> cba
[2] convert_hex_to_ascii args=686766 kwargs= [ok] -> hgf
[3] convert_hex_to_ascii args=6365646362 kwargs= [ok] -> cedcb
[4] convert_hex_to_ascii args=686
```


**D · turn 1 tool-return excerpt:**

```text
hgfhe
```

**Visible-feedback excerpt (prefix):**

```text
Python output:
Out[1]: 'hgfhe'


Tool execution trace (actual calls, in execution order):
[1] convert_hex_to_ascii args=636261 kwargs= [ok] -> cba
[2] convert_hex_to_ascii args=686766 kwargs= [ok] -> hgf
[3] convert_hex_to_ascii args=6365646362 kwargs= [ok] -> cedcb
[4] convert_hex_to_ascii args=686
```


Full evidence: `runs/eval/eval_freeze_v1_20261130_020552/EVAL/C/message_decoder_shortest_caesar_decoded_message_EVAL-C-message_decoder_shortest_caesar_decoded_message-s4051/turns.jsonl` and `runs/eval/eval_freeze_v1_20261130_020552/EVAL/D/message_decoder_shortest_caesar_decoded_message_EVAL-D-message_decoder_shortest_caesar_decoded_message-s4051/turns.jsonl`. The offline replay in `report/demo/index.html` shows all turns and full feedback for these records.
