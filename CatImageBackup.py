import requests
import json
from urllib.parse import quote


def download_cat_image(text, token, group_name):
    #  Получаем картинку
    encoded_text = quote(text, safe='')
    url = f"https://cataas.com/cat/says/{encoded_text}"

    response = requests.get(
        url,
        params={"fontSize": 50, "fontColor": "white"},
        headers={"Accept": "image/*"},
        timeout=30
    )

    if 'image' not in response.headers.get('Content-Type', ''):
        print(f"Не изображение: {response.headers.get('Content-Type')}")
        return False

    #Создание папки на Яндекс.Диске
    folder_url = "https://cloud-api.yandex.net/v1/disk/resources"
    headers = {"Authorization": f"OAuth {token}"}
    requests.put(folder_url, headers=headers, params={"path": group_name})

    #Получаем ссылку для загрузки
    upload_url = "https://cloud-api.yandex.net/v1/disk/resources/upload"
    params = {
        "path": f"{group_name}/{text}.jpg",
        "overwrite": "true"
    }
    r = requests.get(upload_url, headers=headers, params=params)
    href = r.json()['href']

    #Загружаем файл
    upload_resp = requests.put(href, data=response.content)

    if upload_resp.status_code in [201, 200]:
        print("Картинка загружена!")

        #Получаем информацию о файле для JSON
        info = requests.get(folder_url, headers=headers, params={"path": f"{group_name}/{text}.jpg"}).json()

        file_info = [{
            "filename": f"{text}.jpg",
            "size_bytes": info.get("size", 0),
            "text_on_image": text
        }]

        #Сохраняем JSON
        with open(f"{group_name}_info.json", "w", encoding="utf-8") as f:
            json.dump(file_info, f, ensure_ascii=False, indent=2)

        return True
    else:
        print(f"Ошибка загрузки: {upload_resp.status_code}")
        return False


if __name__ == "__main__":
    text = input("Текст: ").strip()
    token = input("Токен: ").strip()
    group = input("Группа: ").strip()

    download_cat_image(text, token, group)