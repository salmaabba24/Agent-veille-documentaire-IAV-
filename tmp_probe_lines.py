import io

p = "src/resume_llama.py"
src = io.open(p, encoding="utf-8").read()
lines = src.splitlines()
print("total", len(lines))
for i in range(18, 40):
    print(i + 1, repr(lines[i]))