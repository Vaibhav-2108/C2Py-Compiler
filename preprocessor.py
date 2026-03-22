def preprocess(code):

    lines = code.split("\n")
    processed_lines = []

    for line in lines:

        stripped = line.strip()

        # ignore header files
        if stripped.startswith("#include"):
            continue

        # ignore other preprocessor directives
        if stripped.startswith("#"):
            continue

        processed_lines.append(line)

    return "\n".join(processed_lines)