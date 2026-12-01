from pathlib import Path

def read_input(year: int, day: int) -> str:
    input_path = (
        Path(__file__).resolve().parents[2] / "resources" / str(year) / f"day{day}.txt"
    )
    return input_path.read_text(encoding="utf-8")

def read_input_lines(year: int, day: int) -> list [ str ]:
    return read_input(year, day).splitlines()
