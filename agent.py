import os
import re
import ollama
from datetime import datetime

MODEL_NAME = "llama3"

def clean_code(text, tag):
    """Очищает текст от мусора и markdown-оберток кода"""
    text = re.sub(r'```[a-z]*', '', text).replace('```', '')
    return text.strip()

def generate_assets(user_prompt: str):
    system_prompt = (
        "Ты - узкоспециализированный робот-генератор DWH. "
        "Твой ответ ДОЛЖЕН содержать только два блока, разделенных метками.\n"
        "Формат ответа:\n"
        "---SQL---\n(здесь только чистый SQL код создания таблицы)\n"
        "---MD---\n(здесь только описание таблицы в формате Markdown)\n"
        "Никаких приветствий и лишних слов."
    )

    try:
        print(f"[*] Обращаюсь к {MODEL_NAME}...")
        response = ollama.generate(model=MODEL_NAME, system=system_prompt, prompt=user_prompt)
        content = response['response']
        
        if "---SQL---" in content and "---MD---" in content:
            sql_part = content.split("---SQL---")[1].split("---MD---")[0]
            md_part = content.split("---MD---")[1]
            
            sql_final = clean_code(sql_part, "sql")
            md_final = md_part.strip()

            output_dir = "output"
            os.makedirs(output_dir, exist_ok=True)
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")

            with open(f"{output_dir}/table_{ts}.sql", "w", encoding="utf-8") as f:
                f.write(sql_final)
            with open(f"{output_dir}/schema_{ts}.md", "w", encoding="utf-8") as f:
                f.write(md_final)

            print(f"[+] Успех! Файлы в /{output_dir}")
        else:
            print("[!] Модель нарушила формат ответа. Попробуй еще раз.")

    except Exception as e:
        print(f"[!] Ошибка: {e}")

if __name__ == "__main__":
    task = input("Опишите таблицу: ")
    generate_assets(task or "Таблица тестовая: id, name")