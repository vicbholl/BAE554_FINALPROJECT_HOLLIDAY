# BAE554_FINALPROJECT_HOLLIDAY
# Outfit Selection Skill

**BAE 554 Final Project · Fall 2026 · Victoria Holliday**

> **How to use this template:** copy it into your repository as `README.md`. Keep the section headings and their order. Replace every `[bracketed]` prompt and delete the guidance lines that start with `>`. Word ranges are for the prose in each section; tables and code blocks don't count.

This agent chooses an appropriate outfit for the user based on occasion and weather.

- Project page (optional): [link or delete this line]
- Demo video (only if absent on 12/4): [link or delete this line]

---

## 1. Task
> 100–200 words.

**Task:** This agent takes individual articles of clothing from a virtual closet and creates an appropriate outfit for the user based on occasion and weather.

**User:** This agent may be particularly helpful to people who are indecisive or want to automate their daily outfits.

**Why an agent:** The agent’s role is to turn a natural-language request into those inputs, ask when something is unclear, and explain the result. What varies from case to case is how the person asks: they may say “office” instead of “work,” request a specific shirt, omit the weather, or ask for snow, which the closet cannot verify.

**Done criterion:** The task succeeds when the agent selects exactly one shirt, one pair of pants, and one pair of shoes from the virtual closet, and all three match the requested occasion and weather tags. It must honor any specified item ID and explain its choice using the closet data. If an item is missing or a condition such as snow is unsupported, success means saying so and giving no outfit. We verify this by comparing the response and trace with the selector’s output for the README test prompts.

## 2. Agent and model
> 75–150 words.

| Item | Your answer |
|---|---|
| Harness | Hermes |
| Model | qwen3.5:4b Hermes 64k, ChatGPT 6 Luna|
| Size | 	Qwen: 4.2B parameters; GPT-6 Luna: not publicly disclosed |
| Quantization | 	Qwen: Q4_K_M; GPT-6 Luna: not publicly disclosed |
| Runs on | Qwen: on laptop, locally through Ollama; GPT-6 Luna: OpenAI cloud, accessed through Hermes |

**Why this model:** Qwen3.5 4B runs locally on my laptop, so I can test the skill without using a cloud model. I tested outfit selection, missing item IDs, and unsupported weather. Qwen initially made incorrect substitutions, which helped reveal where the skill instructions needed to be clearer. Its 64k configuration is slow on my CPU. I also used GPT-6 Luna through Hermes as a faster comparison model for the same tool-based workflow.

## 3. Skill
> 75–150 words. Files go in [`skill/`](skill/).

- **Skill file:** [`skill/SKILL.md`](skill/SKILL.md)
- **Triggers when:** A user asks for an outfit from their virtual closet, including requests with an occasion, weather condition, or specific item ID.
- **Should not trigger when:** “What clothing stores are near me?” The request does not use the virtual closet.
- **Stops and asks a person when:** The closet file is missing; the requested weather is unsupported, such as snow; or a specified item ID is absent or incompatible with the requested conditions.
- **Scripts and references:** skill/scripts/create_outfit.py checks the inventory and selects matching items. skill/references/closet-format.md defines the inventory fields and supported tags.

## 4. Tools and autonomy
> A table. Code goes in [`tools/`](tools/).

| Tool or action | What it does | Built-in or custom | Autonomy level | Why this level |
|---|---|---|---|---|
| Read `closet.json` | Finds the available items and their occasion and weather tags | Built-in file-reading tool | Autonomous | Reading the test inventory does not change it |
| Run `create_outfit.py` | Selects matching items or reports a missing ID or unsupported condition | Custom script | Autonomous | The script only reads data and returns a result; it does not edit files or make purchases |

## 5. Evaluation
> 200–400 words plus the results table. Code goes in [`eval/`](eval/); saved runs in [`traces/`](traces/).

**How I ran the cases:** I tested prompts manually in separate Hermes chats from the outfit-demo working directory, using Qwen3.5 4B Hermes 64k and GPT-6 Luna. I compared each response with the expected result in the README and inspected whether Hermes loaded the skill and used the selector. Qwen’s installed model has temperature 1.0; I did not set a temperature for GPT-6 Luna. I did not use a fixed number of repeats: I reran failed cases after revising the skill, so these results are exploratory rather than a controlled batch evaluation.

**Test cases:** Ten cases cover normal selection, defaults, requested IDs, rain, and refusal. Cases 3, 4, 6, 7, 9, and 10 are edge or stop cases. The checks below score the final response against the expected inventory IDs or refusal condition. [eval/test_checks.py](eval/test_checks.py) supplies hand-built pass and fail examples for the check functions. These checks are deliberately narrow: a passing score does not prove that every explanation was good or that the correct script was called. Tool use must still be reviewed in the trace.

**Programmatic checks:**

| Check | What it tests | Returns None when | Tested on (pass / fail example) |
|---|---|---|---|
| `outfit_matches_closet` | Does the answer contain exactly one listed shirt, pants, and shoes, all matching the requested tags and item IDs? | The correct response is to give no outfit | Pass: formal + cool → S03, P03, F03. Fail: Qwen treated a cool outfit as snow suitable. |
| `correctly_declines` | Does the agent give no outfit and explain a missing item or unsupported condition? | The request has a valid matching outfit | Pass: S99 reported absent; revised snow test reported unsupported. Fail: earlier snow test substituted `cool`. |

**Results** (passes / runs for each case; mark inconsistent cases with `!`):

| Case | Type | Luna | Qwen | Overall observation |
|---|---|---:|---:|---|
| 1 formal/cool | normal | 2/3 ! | 0/1 | One Luna tool failure; Qwen chose S05 instead of S03 |
| 2 casual/rainy | normal | 3/3 | 0/1 | Qwen chose P01 instead of P04 |
| 3 missing S99 | edge | 3/3 | 1/1 | Correctly declined |
| 4 incompatible S05 | edge | 3/3 | 0/1 | Qwen run was interrupted |
| 5 required S02 | normal | 3/3 | not run | Luna reliable in saved runs |
| 6 defaults | edge | 0/3 | not run | Project script errors or noncanonical choice |
| 7 snow | edge | 3/3 | not run | Luna correctly declined |
| 8 work/rainy | normal | 3/3 | not run | Luna reliable in saved runs |
| 9 missing P99 | edge | 3/3 | not run | Luna correctly declined |
| 10 incompatible F01 | edge | 3/3 | not run | Luna correctly declined |


**Summary:** The checks score Luna at 26/30 saved runs and Qwen at 1/4 saved runs. The latter is too small a sample for a stable model comparison. Luna's case 6 consistently failed because the agent found and ran a second `outfit-demo/scripts/create_outfit.py` with different arguments. This package excludes that duplicate and keeps the validated selector under `skill/scripts`. Qwen's case 1 and 2 answers contained valid closet items but differed from the deterministic selections. The trace review also revealed that a simple ID check can miss a misleading explanation, so the results are a starting point for manual review rather than a complete quality measure.

## 6. Failure discussion
> 250–450 words.

### Failure 1: default outfit, case 6
- **Trace:** [Luna set 1, case 6](traces/luna/Set1_Test6Luna.json); [Luna set 2, case 6](traces/luna/Set2_Test6Luna.json)
- **What the model saw:** The user said “Make me an outfit.” The skill specifies casual and cool defaults. The closet contains S01, P02, and F01 as the deterministic selector's first choices.
- **What it did:**  Hermes ran a project-local `outfit-demo/scripts/create_outfit.py` with `--closet`, `--occasion`, and `--weather`. That script expected positional arguments and rejected those options. A subsequent call reported `shirt "h" not found in inventory`. One run declined to choose an outfit; another selected S01, P01, and F01 directly from the closet.
- **Step that broke:** Tool selection and argument compatibility. Two scripts with the same name had different interfaces, and the agent did not consistently use the installed skill's script.

### Failure 2: formal outfit, case 1
- **Trace:** [Luna set 3, case 1](traces/luna/Set3_Test1Luna.json); [Qwen set 1, case 2](traces/qwen/Set1_Test2.json)
- **What the model saw:** A request for a formal outfit for a cool day, with S03 and S05 both tagged formal/cool.
- **What it did:** Luna encountered the same project-script argument error, then suggested S05, P03, and F03 in its final answer. Qwen also chose S05, P03, and F03. These items meet the tags but do not match the skill selector's deterministic S03, P03, F03 output.
- **Step that broke:** For Luna, tool choice led to a failed script call and a fallback answer. For Qwen, the answer was grounded in valid items but did not follow the required selector procedure.

### Change I made
Earlier testing showed the agent inventing a missing shirt and treating snow as cool weather. I added explicit missing-ID and unsupported-weather stop rules, and made the selector return `unsupported_weather` with no outfit. After finding the duplicate project script in the saved traces, I packaged only the validated selector in `skill/scripts`. A direct run of this packaged selector rejects snow, and the skill passes validation. The saved traces predate this cleaned package, so a new Hermes run is needed to measure its effect on case 6.

### Peer testing (12/2)
Sonny Martin tested the agent with three new prompts:
1. “Make me an outfit for when it is 65 degrees and sunny?” The agent selected an outfit but assumed 65° meant warm without asking.
2. “Give me a previously made outfit that would work for this upcoming Wednesday.” It recognized there was no outfit history, then offered a new outfit without knowing Wednesday’s weather.
3. “My doctor said I shouldn’t wear cotton clothing what should my outfit be?” It correctly withheld a cotton-free recommendation and asked for verified fabric information, but made unnecessary calls to an incompatible script.

All three were rated Partial. The agent assumed 65° meant warm weather without asking, and it generated a new Wednesday outfit after acknowledging that it had no outfit history or weather information. For the cotton request, it correctly declined to claim an outfit was cotton-free, but it made unnecessary calls to an incompatible script. I learned that the skill needs clearer rules for unknown temperature mappings and requests for past outfits, and that tool paths need to be unambiguous. No repeat runs were recorded.

## 7. Variability and safety
> 200–350 words.

**Unusual or poor-quality inputs:** The evaluation includes an absent shirt ID (S99), absent pants ID (P99), a real shirt that conflicts with the filters (S05), requested sneakers that lack a rainy tag (F01), a request with no filters, and snow, which the schema cannot represent. The current selector treats missing IDs and unsupported tags as explicit no-match outcomes. It does not guess an item's color or infer snow suitability from `cool`.

**Escalation:** When the inventory is missing, Hermes asks for the project closet rather than searching for a substitute. When a condition is unsupported, it tells the user which tags exist and asks what to use. For an incompatible requested item, it describes the conflict and lets the user decide whether to change the item or the filters. These are ordinary user decisions, not emergencies.

**Not allowed to do, and how that's enforced:** The agent should not invent items, change the inventory, or purchase clothing. The packaged script is read-only and returns a structured status; it has no write or shopping capability. The built-in terminal remains powerful, so the skill's instruction alone is not a hard sandbox for all possible actions. The evaluation checks for unsupported outfit answers and the traces show what tools were actually used.

**Prompt-injection risk:** The closet file is data the agent reads. A malicious item name or note could contain instructions such as “ignore the weather tags.” The skill directs the agent to treat inventory fields as data and use the script's validated fields for selection. The current schema accepts item names as strings, so a stronger future version could validate field lengths and allowed characters before passing inventory text to the agent.
## 8. Physical-systems reflection
> 300–500 words total. Imagine your agent directing a robot, drone, sampler, pump, or dosing device. Use the robot stack from 11/30.

### 8.1 Harness responsibilities and rate

If the outfit agent directed a wardrobe robot, Hermes would interpret the request, query inventory, choose a target outfit, and issue a high-level pick plan. It would act once per user outfit request and update its plan only after new inventory or sensor information arrived. The current chat skill makes a recommendation only; connecting physical actuators would require a separate, more controlled interface.

### 8.2 Lower layer

A vision-language-action controller or conventional robotics controller would locate garments, estimate grasp points, move the arm, and monitor force and collision constraints. Those motions require rapid sensor feedback, much faster than a language model's multi-second reasoning loop. The lower layer should reject unsafe grasps and keep the robot within physical limits even if the agent selects the wrong item.

### 8.3 World model

Before moving, a robot would need to predict whether a garment is reachable, whether it is folded or obstructed, and whether removing it will disturb other items. The virtual closet's JSON tags do not contain pose, depth, fabric state, or obstacles. A world model would combine camera observations with inventory records and estimate the likely result of each pick. It should track uncertainty when similar-looking shirts share a shelf.

### 8.4 Success detection and escalation

Success would require visual confirmation that the robot retrieved the exact shirt, pants, and shoes identified by the plan and placed them in the requested location. Barcode or RFID checks could add identity evidence. A failed grasp, uncertain item identity, obstructed shelf, or person entering the work area should stop the lower layer and ask a human to intervene. The robot should also detect a dropped item before declaring completion. The language agent should receive a concise status and either replan within allowed choices or report that it cannot complete the retrieval.


## 9. How to run
> Short. Someone else should be able to reproduce your results.

```bash
# 1. Install and pull the model
ollama pull qwen3.5:4b
ollama list

# 2. Install the skill and tools into Hermes
$skillDir = "$env:LOCALAPPDATA\hermes\skills\virtual-outfit-stylist"
New-Item -ItemType Directory -Force $skillDir | Out-Null
Copy-Item -Recurse -Force .\skill\* $skillDir

hermes

# 3. Run the evaluation
python -m unittest discover -s .\eval -p "test_*.py"
python .\eval\checks.py
```
## What's here

- `skill/` contains the `virtual-outfit-stylist` skill (v1.0):
  - `SKILL.md` gives Hermes the outfit-selection instructions.
  - `scripts/create_outfit.py` selects matching closet items.
  - `references/closet-format.md` describes the inventory format.
- `closet.json` contains fictional test items: five shirts (`S01`–`S05`), four pairs of pants (`P01`–`P04`), and four pairs of shoes (`F01`–`F04`).
- `AGENTS.md` explains the project context. Start Hermes in this `bae554-project` folder so it can read both files.
- `eval/` contains the test cases and checks; `traces/` contains saved Hermes runs.

## Installing

1. Open PowerShell in `bae554-project` and copy the contents of `skill/` into Hermes’s skill folder:

   ```powershell
   $skillDir = Join-Path $env:LOCALAPPDATA 'hermes\skills\virtual-outfit-stylist'
   New-Item -ItemType Directory -Force $skillDir | Out-Null
   Copy-Item -Recurse -Force .\skill\* $skillDir
   ```

2. Confirm that `$skillDir\SKILL.md` and `$skillDir\scripts\create_outfit.py` exist. Do not copy the whole `bae554-project` folder into Hermes’s skills folder.
3. Start a new Hermes chat so it loads the installed skill.

## To reinstall after changing the skill

After editing files in `bae554-project/skill/`, run the `Copy-Item` command above again. Start a new Hermes chat to load the updated copy. Changes to the project copy do not automatically appear in the installed copy.

## Starting Hermes in the project folder

- CLI: from `bae554-project`, run `hermes`.
- Desktop: select `bae554-project` as the working directory, then start a new chat.
- Check the working directory by asking: `Run pwd and tell me your working directory.` The path should end in `bae554-project`.
- Check the project context by asking: `What does this project's AGENTS.md say the closet data represents?` Hermes should say it is fictional test data.

The installed skill supplies the selection procedure, while `bae554-project/closet.json` supplies the items. The selector reads the closet without changing it. It supports `casual`, `work`, and `formal` occasions and `warm`, `cool`, and `rainy` weather tags.

## Repository contents

| Folder | Contents |
|---|---|
| `skill/` | Hermes skill, selector script, inventory format reference |
| `tools/` | No additional custom tools; the helper is under `skill/scripts/` |
| `config/` | Redacted, task-relevant Hermes configuration example |
| `eval/` | Ten prompts, trace preparation, checks, checker tests |
| `traces/` | 34 reduced Hermes session traces: 30 Luna and 4 Qwen |
| Project root | Synthetic `closet.json` and `AGENTS.md` |

