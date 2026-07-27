import os

def main():
    log_path = r"C:\Users\chuang\.gemini\antigravity-ide\brain\43d3620f-8a6d-4169-99d1-5587d43b5de7\.system_generated\tasks\task-222.log"
    if not os.path.exists(log_path):
        print("Log file not found.")
        return
        
    with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()
        
    print(f"Content length: {len(content)}")
    
    # Search for '自訂' or '自订'
    queries = ["自訂", "自订", "個人", "个人", "MY_FIELD", "MyField"]
    for q in queries:
        count = content.count(q)
        print(f"Occurrences of '{q}': {count}")
        if count > 0:
            # Print lines containing it
            lines = content.splitlines()
            for line in lines:
                if q in line:
                    print(f"  Line: {line[:120]}")

if __name__ == "__main__":
    main()
