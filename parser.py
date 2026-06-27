
import pdfplumber
import re
import json

PDF_FILE = r"uploads/Hệ hỗ trợ quyết định HUBT (2TC) - Full 2026.pdf"
OUTPUT_FILE = "static/data/HHTQD.json"


def clean_line(line):
    if not line:
        return None

    line = line.strip()

    if not line:
        return None

    lower = line.lower()

    trash = [
        "eduquiz.vn",
        "eduquiz -",
        "nền tảng thi trắc nghiệm",
        "internet vạn vật - iot"
    ]

    for t in trash:
        if t in lower:
            return None

    if line.startswith("https://"):
        return None

    if re.match(r"^\d{1,2}:\d{2}", line):
        return None

    if re.match(r"^\d+/\d+$", line):
        return None

    return line


def read_pdf():
    text = []

    with pdfplumber.open(PDF_FILE) as pdf:

        for page in pdf.pages:

            page_text = page.extract_text()

            if not page_text:
                continue

            lines = page_text.split("\n")

            for i,line in enumerate(lines):

                line = clean_line(line)

                if not line:
                    continue

                text.append(line)

    return "\n".join(text)
def normalize_text(text):

    text = re.sub(r"\s+", " ", text)

    return text.strip()

def split_blocks(text):

    pattern = r"(Câu\s+\d+\s*\(.*?\))"

    parts = re.split(pattern, text)

    blocks = []

    i = 1

    while i < len(parts):

        title = parts[i]
        body = parts[i + 1] if i + 1 < len(parts) else ""

        blocks.append((title + body).strip())

        i += 2

    return blocks
def merge_broken_lines(lines):

    merged = []
    current = ""

    for line in lines:

        test = line.lstrip("*").strip()

        if re.match(r'^(HA\(\d+\)|[A-D][\.\)])', test):

            if current:
                merged.append(current.strip())

            current = line

        else:

            if current:
                current += " " + line
            else:
                current = line

    if current:
        merged.append(current.strip())

    return merged

def parse_block(block):
    """
    Parse 1 block câu hỏi
    """

    lines = [x.strip() for x in block.splitlines() if x.strip()]

    if len(lines) < 3:
        raise ValueError("Block quá ngắn")

    # -------------------------------------------------
    # Tìm dòng chứa HA(...)
    # -------------------------------------------------

    q_line_index = -1

    for i, line in enumerate(lines):
        if "HA(" in line:
            q_line_index = i
            break

    if q_line_index == -1:
        raise ValueError("Không tìm thấy HA(...)")

    question_line = lines[q_line_index]

    # -------------------------------------------------
    # Lấy nội dung câu hỏi
    # -------------------------------------------------

    if "=" in question_line:
        question_text = question_line.split("=", 1)[1].strip()
    else:
        question_text = question_line

    question_text = question_text.strip()

    # bỏ dấu ngoặc kép
    question_text = question_text.replace('"', '')
    question_text = question_text.replace('“', '')
    question_text = question_text.replace('”', '')

    # -------------------------------------------------
    # Các dòng sau là đáp án
    # -------------------------------------------------

    answer_lines = lines[q_line_index + 1:]

    options = []
    correct_index = None

    for ans in answer_lines:

        ans = ans.strip()

        if not ans:
            continue

        is_correct = False

        if ans.startswith("*"):
            is_correct = True
            ans = ans[1:].strip()

        options.append(ans)

        if is_correct:
            correct_index = len(options) - 1

    if len(options) < 2:
        raise ValueError("Không đủ đáp án")

    if correct_index is None:
        raise ValueError("Không tìm thấy đáp án đúng (*)")

    return {
        "question": question_text,
        "options": options,
        "answer": correct_index
    }


def main():

    print("=" * 60)
    print("Đọc PDF...")
    print("=" * 60)

    text = read_pdf()

    print("Tách câu hỏi...")

    blocks = split_blocks(text)

    print("Tìm thấy:", len(blocks), "block")

    questions = []

    failed = []

    for i, block in enumerate(blocks):

        q = parse_block(block)

        if q:

            q["id"] = len(questions) + 1

            questions.append(q)

        else:

            failed.append(i + 1)

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            questions,
            f,
            ensure_ascii=False,
            indent=4
        )

    print("=" * 60)
    print("Parse thành công:", len(questions))
    print("Lỗi:", len(failed))
    print("=" * 60)

    if failed:

        print("\n10 block lỗi đầu tiên:")

        for x in failed[:10]:
            print("Block", x)
        print("\n===== 5 BLOCK LỖI ĐẦU =====")

        for n in failed[:5]:
            print("\n" + "=" * 80)
            print(f"BLOCK {n}")
            print("=" * 80)

            idx = n - 1
            print(blocks[idx])

    print("\nTEST 3 CÂU ĐẦU\n")

    for q in questions[:3]:

        print("ID:", q["id"])
        print("Q :", q["question"])

        for i, a in enumerate(q["options"]):

            mark = "✓" if i == q["answer"] else " "

            print(f"  [{i}] {mark} {a}")

        print()


if __name__ == "__main__":
    main()

