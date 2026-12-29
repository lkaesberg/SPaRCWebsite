"""Rows for the two overview pages. Every fact was read in the linked source on 29 December 2026."""
LLM = [
 # name, url, year, task, size, human, data, group
 ("knowledge", "MMLU", "https://github.com/hendrycks/test", 2020, "Exam questions in 57 subjects, four options each", "about 14,000", "34.5% (crowd workers without special training)", "Public"),
 ("knowledge", "MMLU-Pro", "https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro", 2024, "A harder MMLU in 14 fields, up to ten options", "12,032", "Not reported", "Public"),
 ("knowledge", "GPQA", "https://github.com/idavidrein/gpqa", 2023, "Graduate-level biology, physics and chemistry questions", "448, of which 198 are the Diamond set", "65% (experts in the field), 34% (other skilled people with web access)", "Public on request"),
 ("knowledge", "Humanity's Last Exam", "https://lastexam.ai", 2025, "Expert questions in more than 100 subjects, some with an image", "2,500", "Not reported", "Public on request, plus a private set"),
 ("reasoning", "ARC-AGI-2", "https://arcprize.org/arc-agi/2", 2025, "Work out the rule behind a few grid examples and apply it", "120 per evaluation set", "66% of attempts by members of the public; at least two people solved every task", "One public set, two hidden sets"),
 ("reasoning", "ARC-AGI-3", "https://arcprize.org/arc-agi/3", 2026, "Explore small game worlds without instructions and find the goal", "135 environments", "People solved every environment", "25 public, 110 hidden"),
 ("reasoning", "SPaRC", "/", 2025, "Draw one line through a grid so that every rule holds", "500", "98.0% (majority of three people, on 100 puzzles)", "Public, with solutions"),
 ("reasoning", "BIG-Bench Hard", "https://github.com/suzgunmirac/BIG-Bench-Hard", 2022, "23 logic, language and algorithm tasks", "6,511", "67.7% (average rater), 94.4% (best rater)", "Public"),
 ("maths", "AIME", "https://matharena.ai", "yearly", "US high-school competition problems with a whole number as the answer", "30 a year", "84.35% (top 1% of participants, 2025)", "Public after each contest"),
 ("maths", "FrontierMath", "https://epoch.ai/frontiermath", 2024, "Original problems from undergraduate to research level", "338", "19% (average team), on 23 of the problems", "Private, 12 public examples"),
 ("coding", "HumanEval", "https://github.com/openai/human-eval", 2021, "Write a Python function from its description", "164", "Not reported", "Public"),
 ("coding", "LiveCodeBench", "https://livecodebench.github.io", 2024, "Solve programming contest problems, sorted by date", "1,055 (version 6)", "Not reported", "Public, with dates"),
 ("coding", "SWE-bench", "https://www.swebench.com", 2023, "Fix a real GitHub issue in a Python project", "2,294, of which 500 are the Verified set", "Not reported", "Public"),
 ("coding", "Terminal-Bench", "https://www.tbench.ai", 2025, "Finish a realistic job in a command line", "66 (version 4.1)", "Not reported", "Public, changes with each version"),
 ("general", "IFEval", "https://github.com/google-research/google-research/tree/master/instruction_following_eval", 2023, "Follow instructions a program can check, such as a word limit", "541", "Not reported", "Public"),
 ("general", "LiveBench", "https://livebench.ai", 2024, "Agent jobs and short questions, renewed over time", "464 (December 2026)", "Not reported", "Private since version 2"),
 ("general", "Arena (formerly LMArena)", "https://arena.ai", 2023, "Answer a visitor's question better than an anonymous rival", "No fixed set", "People are the judges", "Live questions from users"),
]
SPATIAL = [
 # group, name, url, year, input, skill, size, human, best in its paper, paper
 ("text", "SPaRC", "/", 2025, "Text, or image", "Plan a path through a grid under several rules", "500", "98.0%", "o4-mini, 15.8%", "https://arxiv.org/abs/2505.16686"),
 ("text", "SiT-Bench", "https://github.com/binisalegend/SiT-Bench", 2026, "Text", "Navigate and take perspectives in described scenes", "3,892", "74.42%", "Gemini 3 Flash, 59.46%", "https://arxiv.org/abs/2601.03590"),
 ("text", "SpatialEval", "https://spatialeval.github.io/", 2024, "Text, image or both", "Read maps, mazes and grids", "4,635 per input type", "Not reported", "GPT-4o, 41.0% on mazes and 98.9% on grids", "https://arxiv.org/abs/2406.14852"),
 ("text", "StepGame", "https://github.com/ZhengxiangShi/StepGame", 2022, "Text", "Chain up to ten stated positions", "100,000", "Not reported", "TP-MANN, 52.99% for up to five steps", "https://arxiv.org/abs/2204.08292"),
 ("text", "SPACE", "https://github.com/apple/ml-space-benchmark", 2024, "Text, image, video", "Mental rotation, perspective and route finding from cognitive science", "about 2,400", "80 to 100% with images on large-scale tasks", "Differs by task", "https://arxiv.org/abs/2410.06468"),
 ("vision", "VSI-Bench", "https://vision-x-nyu.github.io/thinking-in-space.github.io/", 2024, "Video", "Remember the layout, distances and sizes of a room", "5,130", "79.2 (400 questions)", "Gemini 1.5 Pro, 48.8 on the same questions", "https://arxiv.org/abs/2412.14171"),
 ("vision", "OmniSpatial", "https://qizekun.github.io/omnispatial/", 2025, "Image", "Motion, spatial logic and perspective taking", "about 1,500", "92.63%", "o3, 56.33%", "https://arxiv.org/abs/2506.03135"),
 ("vision", "MMSI-Bench", "https://github.com/InternRobotics/MMSI-Bench", 2025, "Several images", "Combine views to find positions and motion", "1,000", "97.2%", "GPT-5, 41.9%", "https://arxiv.org/abs/2505.23764"),
 ("vision", "MindCube", "https://mll-lab-nu.github.io/mind-cube", 2025, "Several images", "Build a mental model of a scene, hidden objects included", "21,154", "94.55% (1,050 questions)", "DeepSeek-VL2-Small, 47.62% on all questions", "https://arxiv.org/abs/2506.21458"),
 ("vision", "SpatialViz-Bench", "https://wangst0181.github.io/SpatialViz-Bench/", 2025, "Image", "Rotation, folding and cross-sections", "1,180", "82.46%", "Gemini 2.5 Pro, 44.66%", "https://arxiv.org/abs/2507.07610"),
 ("vision", "BLINK", "https://zeyofu.github.io/blink/", 2024, "One or more images", "Basic visual perception, partly spatial", "3,807", "95.70%", "GPT-4o, 59.03%", "https://arxiv.org/abs/2404.12390"),
 ("vision", "CV-Bench", "https://huggingface.co/datasets/nyu-visionx/CV-Bench", 2024, "Image", "Position, counting, depth and distance", "2,638", "Not reported", "Cambrian-1-34B, 74.0% in 2D and 79.7% in 3D", "https://arxiv.org/abs/2406.16860"),
 ("vision", "SpatialRGPT-Bench", "https://www.anjiecheng.me/SpatialRGPT", 2024, "Image with marked regions", "Judge size, distance and direction in 3D", "1,406", "Not reported", "SpatialRGPT, 92.69% on questions without numbers", "https://arxiv.org/abs/2406.01584"),
 ("vision", "What'sUp", "https://github.com/amitakamath/whatsup_vlms", 2023, "Image", "Tell on, under, left of and right of apart", "820", "100% (estimate from 100 samples)", "BLIP-VQA, 47.8%", "https://arxiv.org/abs/2310.19785"),
]


def link(name, url):
    return f'<a href="{url}">{name}</a>'


def make(head, rows, label):
    h = "".join(f'<th scope="col">{x}</th>' for x in head)
    b = "\n".join("<tr>" + f'<th scope="row">{r[0]}</th>' + f'<td class="year">{r[1]}</td>' + "".join(f"<td>{c}</td>" for c in r[2:]) + "</tr>" for r in rows)
    return f'<div class="table" tabindex="0" role="region" aria-label="{label}"><table class="wide"><thead><tr>{h}</tr></thead><tbody>\n{b}\n</tbody></table></div>'


def llm(group):
    return make(["Benchmark", "Year", "What the model does", "Test items", "Human result", "Test data"],
                [(link(n, u), y, t, s, h, d) for g, n, u, y, t, s, h, d in LLM if g == group], f"LLM benchmarks: {group}")


def spatial(group):
    return make(["Benchmark", "Year", "Input", "Skill", "Test items", "Humans", "Best model in the paper"],
                [(link(n, u), y, i, k, s, h, f'{b} (<a href="{p}">paper</a>)') for g, n, u, y, i, k, s, h, b, p in SPATIAL if g == group], f"Spatial reasoning benchmarks: {group}")
