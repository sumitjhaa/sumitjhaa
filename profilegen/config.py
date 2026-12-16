"""Everything personal or stylistic lives here; the rest of the package is generic.
Edit this file to change what the profile says; the daily workflow re-renders it."""
from dataclasses import dataclass
from datetime import date

USERNAME = "sumitjhaa"
NAME = ("Sumit", "Kumar Jha")
ROLES = ["Data Scientist", "ML Engineer", "Researcher", "Software Developer", "Cybersecurity"]
BIRTH_DATE = date(2000, 7, 24)

# (slug, label, icon, url): one linked image per button under the profile image
BUTTONS = [
    ("email", "Email", "mail", "mailto:sumitjha3344@gmail.com"),
    ("linkedin", "LinkedIn", "linkedin", "https://linkedin.com/in/sumitjha3344"),
    ("x", "X / Twitter", "x", "https://x.com/__sumitjha"),
    ("leetcode", "LeetCode", "leetcode", "https://leetcode.com/u/__sumitjha/"),
    ("portfolio", "Portfolio", "globe", "https://sumitjha.vercel.app/"),
]

# Details table rows: (label, [icon names]). Names are keys of assets/icons.json or LOGOS.
STACK = [
    ("Languages", ["python-icon", "cpp", "typescript", "sql"]),
    ("Web", ["react", "nextjs", "django", "fastapi"]),
    ("ML / AI", ["pytorch", "tensorflow", "sklearn", "pandas", "huggingface"]),
    ("Libraries", ["transformers-icon", "lora"]),
    ("Databases", ["postgres", "mongodb", "mysql"]),
    ("DevOps", ["docker", "kubernetes", "ghactions"]),
]
SETUP = [
    ("OS", ["apple", "fedora", "omarchy"]),
    ("Editors", ["zed", "vscode", "neovim"]),
    ("Notebooks", ["jupyter", "colab", "kaggle"]),
]
EDITOR_THEMES = ["catppuccin", "tokyonight", "rosepine", "cyberpunk"]  # keys of PALETTES
RESEARCH = [
    "Transformers & Mixture of Experts", "RAG / GraphRAG", "Agentic AI & Multi-Agent Systems",
    "LoRA / QLoRA / DoRA", "RLHF / DPO / GRPO", "Test-Time Compute & Reasoning",
    "Diffusion Models & Flow Matching", "Vision Transformers & CLIP", "Self-Supervised Learning",
    "State Space Models (Mamba)", "Knowledge Distillation", "Model Quantization & Optimization",
    "World Models & JEPA", "Vision-Language-Action Models",
]
OFF_SCREEN = [("tux", "Linux customization"), ("flask", "Research"), ("hiking", "Hiking"),
              ("airplane", "Travelling"), ("sprout", "Gardening")]

# Markup and notebooks are not programming languages (notebooks are bulky JSON that skews shares).
SKIP_LANGS = {"Jupyter Notebook", "TeX", "BibTeX Style", "CSS", "HTML", "SCSS"}
# Lower-cased GitHub language or repo topic -> icon, for project cards. Add a topic on GitHub to show its icon.
TECH_ICONS = {
    "python": "python-icon", "jupyter notebook": "jupyter", "typescript": "typescript", "javascript": "javascript",
    "c++": "cpp", "html": "html", "css": "css", "shell": "bash", "dockerfile": "docker", "astro": "astro",
    "react": "react", "nextjs": "nextjs", "django": "django", "fastapi": "fastapi", "pytorch": "pytorch",
    "tensorflow": "tensorflow", "scikit-learn": "sklearn", "pandas": "pandas", "huggingface": "huggingface",
    "transformers": "transformers-icon", "postgresql": "postgres", "mongodb": "mongodb", "mysql": "mysql",
    "docker": "docker", "kubernetes": "kubernetes", "github-actions": "ghactions",
}

# Brand colours (light theme, dark theme); dark variants only where the brand colour vanishes on black.
BRAND = {
    "python": ("#3776AB", "#4B8BBE"), "cpp": ("#00599C", "#659AD2"), "typescript": ("#3178C6", "#3178C6"),
    "javascript": ("#C9A800", "#F7DF1E"), "html": ("#E34F26", "#E34F26"), "css": ("#663399", "#9B6BDF"),
    "astro": ("#BC52EE", "#BC52EE"), "bash": ("#3E8A1E", "#4EAA25"), "sql": ("#336791", "#6A9FCB"),
    "react": ("#087EA4", "#61DAFB"), "nextjs": ("#000000", "#FFFFFF"), "django": ("#092E20", "#44B78B"),
    "fastapi": ("#009688", "#009688"), "pytorch": ("#EE4C2C", "#EE4C2C"), "tensorflow": ("#FF6F00", "#FF6F00"),
    "sklearn": ("#F7931E", "#F7931E"), "pandas": ("#150458", "#E70488"), "huggingface": ("#FFB000", "#FFD21E"),
    "lora": ("#7C3AED", "#A78BFA"), "postgres": ("#4169E1", "#6A8EF0"), "mongodb": ("#47A248", "#47A248"),
    "mysql": ("#4479A1", "#F29111"), "docker": ("#2496ED", "#2496ED"), "kubernetes": ("#326CE5", "#5B8DEF"),
    "ghactions": ("#2088FF", "#2088FF"), "apple": ("#000000", "#FFFFFF"), "fedora": ("#51A2DA", "#51A2DA"),
    "omarchy": ("#111111", "#F4F2EE"), "zed": ("#084CCF", "#4D8EFF"), "vscode": ("#007ACC", "#3FA9F5"),
    "neovim": ("#57A143", "#57A143"), "jupyter": ("#F37626", "#F37626"), "colab": ("#E09A00", "#F9AB00"),
    "kaggle": ("#20BEFF", "#20BEFF"), "mail": ("#EA4335", "#EA4335"), "linkedin": ("#0A66C2", "#3B8FE0"),
    "x": ("#000000", "#FFFFFF"), "leetcode": ("#FFA116", "#FFA116"), "tux": ("#111111", "#F4F2EE"),
    "flask": ("#8B2A1E", "#E8D9C4"), "hiking": ("#2E9E5B", "#4CC38A"), "airplane": ("#0EA5E9", "#38BDF8"),
    "sprout": ("#46A758", "#6CCB7D"),
}
# Editor themes have no logos: each is drawn as four signature colours from its official palette.
PALETTES = {
    "catppuccin": ["#CBA6F7", "#F5C2E7", "#89B4FA", "#A6E3A1"],  # Mocha: mauve, pink, blue, green
    "tokyonight": ["#7AA2F7", "#BB9AF7", "#7DCFFF", "#9ECE6A"],  # Night: blue, magenta, cyan, green
    "rosepine": ["#EB6F92", "#F6C177", "#EBBCBA", "#C4A7E7"],    # love, gold, rose, iris
    "cyberpunk": ["#FCEE0A", "#00F0FF", "#FF003C", "#711C91"],   # neon yellow, cyan, red, violet
}


@dataclass(frozen=True)
class Theme:
    name: str
    dark: bool
    ink: str
    muted: str
    track: str
    accent: str
    on_accent: str
    hole: tuple        # banner black hole: (ink colour, highlight colour, overall opacity)
    red: str           # small marks, symbols, doodles and mascots
    paper: str         # the page behind the images (GitHub's background), for cut-outs

    def brand(self, icon):
        """Brand colour of a logo, or the accent for generic symbols."""
        return BRAND[icon][self.dark] if icon in BRAND else self.accent


THEMES = [
    Theme("light", False, ink="#111111", muted="#6B6B6B", track="#DDDAD3", accent="#8B2A1E", on_accent="#FFFFFF",
          hole=("#111111", "#FFFFFF", 0.16), red="#8B2A1E", paper="#FFFFFF"),  # light: faint, so the black name stays readable
    Theme("dark", True, ink="#F4F2EE", muted="#8A8A8A", track="#2A2A2A", accent="#E8D9C4", on_accent="#0E0E0E",
          hole=("#B3261E", "#E8D9C4", 0.6), red="#C0392B", paper="#0D1117"),   # dark: red ink with ivory highlights
]
