
import pdfplumber
import re
import json

PDF_FILE = r"uploads/uploads/Hệ hỗ trợ quyết định HUBT (2TC) - Full 2026.pdff"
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

            for line in page_text.split("\n"):

                line = clean_line(line)

                if line:
                    text.append(line)

    return "\n".join(text)


def split_blocks(text):

    pattern = r"(Câu\s+\d+\s+\(Một đáp án\))"

    parts = re.split(pattern, text)

    blocks = []

    i = 1

    while i < len(parts):

        title = parts[i]
        body = parts[i + 1] if i + 1 < len(parts) else ""

        blocks.append((title + body).strip())

        i += 2

    return blocks


def parse_block(block):

    lines = [x.strip() for x in block.split("\n") if x.strip()]

    if len(lines) < 3:
        return None

    # -----------------------
    # Lấy số câu
    # -----------------------

    m = re.search(r"Câu\s+(\d+)", lines[0], re.I)

    if not m:
        return None

    qid = int(m.group(1))

    body = "\n".join(lines[1:])

    # chuẩn hóa
    body = body.replace("*A.", "\n*A.")
    body = body.replace(" A.", "\nA.")
    body = body.replace(" B.", "\nB.")
    body = body.replace(" C.", "\nC.")
    body = body.replace(" D.", "\nD.")

    body = body.replace(" A)", "\nA)")
    body = body.replace(" B)", "\nB)")
    body = body.replace(" C)", "\nC)")
    body = body.replace(" D)", "\nD)")

    lines = [x.strip() for x in body.split("\n") if x.strip()]

    # =====================================================
    # TÌM DẠNG A B C D
    # =====================================================

    abc_idx = None

    for i, line in enumerate(lines):

        test = line.lstrip("*").strip()

        if re.match(r"^[A-D][\.\)]\s*", test):
            abc_idx = i
            break

    # -----------------------------------------------------
    # DẠNG A/B/C/D
    # -----------------------------------------------------

    if abc_idx is not None:

        question = " ".join(lines[:abc_idx]).strip()

        options = []
        answer = 0

        options = []
        answer = 0

        current = ""
        current_correct = False

        for line in lines[abc_idx:]:

            raw = line

            correct = False

            if raw.startswith("*"):
                correct = True
                raw = raw[1:].strip()

            # bắt đầu đáp án mới
            if re.match(r"^[A-D][\.\)]\s*", raw):

                if current:
                    options.append(current.strip())

                if correct:
                    answer = len(options)

                current = re.sub(
                    r"^[A-D][\.\)]\s*",
                    "",
                    raw
                ).strip()

                current_correct = correct

            else:
                # dòng nối tiếp của đáp án trước
                current += " " + raw.strip()

        if current:
            options.append(current.strip())

        if len(options) >= 2:

            return {
                "id": qid,
                "question": question,
                "options": options,
                "answer": answer
            }

    # -----------------------------------------------------
    # DẠNG KHÔNG CÓ A/B/C/D
    # -----------------------------------------------------

    question = lines[0]

    options = []
    answer = 0

    for line in lines[1:]:

        correct = False

        if line.startswith("*"):
            correct = True
            line = line[1:].strip()

        if not line:
            continue

        if correct:
            answer = len(options)

        options.append(line)

    if len(options) >= 2:

        return {
            "id": qid,
            "question": question,
            "options": options,
            "answer": answer
        }

    return None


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

