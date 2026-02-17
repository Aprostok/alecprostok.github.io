import random
import time
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed


def format_proxy(proxy_str):
    ip, port, user, password = proxy_str.split(":")
    return {
        "http": f"http://{user}:{password}@{ip}:{port}",
        "https": f"http://{user}:{password}@{ip}:{port}",
    }


def execute_task(task, capsolver_key, capmonster_key, proxies, webhook_url):
    auth_token = task["auth_token"]
    payment_id = task["payment_id"]
    restaurant_id = task["restaurant_id"]
    party_sz = task["party_sz"]
    start_date = task["start_date"]
    end_date = task["end_date"]
    start_time = task["start_time"]
    end_time = task["end_time"]
    delay = task["delay"]

    headers = {
        "X-Resy-Auth-Token": auth_token,
        "Authorization": 'ResyAPI api_key="VbWk7s3L4KiK5fzlO7JD3Q5EYolJI7n5"',
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "X-Resy-Universal-Auth": auth_token,
        "Accept-Encoding": "gzip, deflate, br",
        "Host": "api.resy.com",
        "Accept": "application/json, text/plain, */*",
        "Referer": "https://resy.com/",
    }

    while True:
        try:
            select_proxy = format_proxy(random.choice(proxies)) if proxies else {}
            request_kwargs = {"headers": headers}
            if select_proxy:
                request_kwargs["proxies"] = select_proxy

            url = (
                f"https://api.resy.com/4/venue/calendar?"
                f"venue_id={restaurant_id}"
                f"&num_seats={party_sz}"
                f"&start_date={start_date}"
                f"&end_date={end_date}"
            )
            response = requests.get(url, **request_kwargs)

            if response.status_code != 200:
                send_discord_notification(
                    webhook_url,
                    f"(1) Failed to get availability for restaurant {restaurant_id} - {response.text} - {response.status_code}",
                )
                return

            data = response.json()
            if "scheduled" not in data:
                send_discord_notification(
                    webhook_url,
                    f"Unexpected response format for API1 for restaurant {restaurant_id} - {data}",
                )
                return

            for entry in data["scheduled"]:
                if entry["inventory"]["reservation"] == "available":
                    url2 = (
                        f"https://api.resy.com/4/find?"
                        f"lat=0&long=0"
                        f"&day={entry['date']}"
                        f"&party_size={party_sz}"
                        f"&venue_id={restaurant_id}"
                    )
                    response2 = requests.get(url2, **request_kwargs)

                    if response2.status_code != 200:
                        send_discord_notification(
                            webhook_url,
                            f"(2) Failed to get availability for restaurant {restaurant_id}",
                        )
                        return

                    data2 = response2.json()

                    if "results" not in data2:
                        send_discord_notification(
                            webhook_url,
                            f"Unexpected response format for API2 for restaurant {restaurant_id} - {data2}",
                        )
                        return

                    if (
                        "results" in data2
                        and "venues" in data2["results"]
                        and data2["results"]["venues"]
                    ):
                        for slot in data2["results"]["venues"][0]["slots"]:
                            config_token = slot["config"]["token"]
                            parts = config_token.split("/")
                            time_part = parts[8].split(":")[0]
                            if (
                                int(time_part) >= int(start_time)
                                and int(time_part) <= int(end_time)
                            ):
                                book_token = get_details(
                                    entry["date"],
                                    party_sz,
                                    config_token,
                                    restaurant_id,
                                    headers,
                                    select_proxy,
                                )
                                print(f"\nBook_token is: {book_token}")
                                reservation_val = book_reservation(
                                    book_token,
                                    auth_token,
                                    payment_id,
                                    entry["date"],
                                    party_sz,
                                    restaurant_id,
                                    config_token,
                                    headers,
                                    select_proxy,
                                )

                                if "reservation_id" in reservation_val or (
                                    "specs" in reservation_val
                                    and "reservation_id" in reservation_val["specs"]
                                ):
                                    send_discord_notification(
                                        webhook_url,
                                        f"Reservation booked for restaurant {restaurant_id} - {reservation_val}",
                                    )
                                    return
                                else:
                                    send_discord_notification(
                                        webhook_url,
                                        f"Failed to book reservation for restaurant {restaurant_id} - {reservation_val}",
                                    )
                                    return
                    else:
                        send_discord_notification(
                            webhook_url,
                            f"Unexpected response format for API2 for restaurant {restaurant_id} - {data2}",
                        )
                        return
                else:
                    continue
        except Exception as e:
            import traceback

            print("Failed to execute task")
            traceback.print_exc()
            break
        time.sleep(delay / 1000)


def get_details(day, party_size, config_token, restaurant_id, headers, select_proxy):
    url = "http://127.0.0.1:8000/api/get-details"
    payload = {
        "day": day,
        "party_size": party_size,
        "config_token": config_token,
        "restaurant_id": restaurant_id,
        "headers": headers,
        "select_proxy": select_proxy,
    }

    response = requests.post(url, json=payload)

    if response.status_code != 200:
        print(
            f"Failed to get details for restaurant {restaurant_id} - "
            f"{response.text} - {response.status_code}"
        )
        return

    data = response.json()
    return data["response_value"]


def book_reservation(
    book_token,
    auth_token,
    payment_id,
    day,
    party_size,
    restaurant_id,
    config_token,
    headers,
    select_proxy,
):
    url = "http://127.0.0.1:8000/api/book-reservation"
    payload = {
        "book_token": book_token,
        "auth_token": auth_token,
        "payment_id": payment_id,
        "day": day,
        "party_size": party_size,
        "restaurant_id": restaurant_id,
        "config_token": config_token,
        "headers": headers,
        "select_proxy": select_proxy,
    }

    response = requests.post(url, json=payload)
    return response.json()


def send_discord_notification(webhook_url, message):
    if not webhook_url:
        print(f"[Notification] {message}")
        return
    data = {"content": message}
    requests.post(webhook_url, json=data)


def run_tasks_concurrently(tasks, capsolver_key, capmonster_key, proxies, webhook_url):
    with ThreadPoolExecutor(max_workers=len(tasks)) as executor:
        futures = [
            executor.submit(
                execute_task, task, capsolver_key, capmonster_key, proxies, webhook_url
            )
            for task in tasks
        ]
        for future in as_completed(futures):
            try:
                future.result()
            except Exception as e:
                print("Failed to execute task")
                print(e)
