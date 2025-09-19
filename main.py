import os
from urllib.parse import urlparse
import argparse
import requests
from dotenv import load_dotenv


def is_shorten_link(token, url):
    url_parts = urlparse(url)
    if url_parts.netloc != 'vk.cc':
        return False

    stats_api_url = 'https://api.vk.ru/method/utils.getLinkStats'
    key = url_parts.path.replace('/', '')

    params = {
        "access_token": token,
        "key": key,
        "interval": 'forever',
        "v": '5.199'
    }

    response = requests.get(
        stats_api_url,
        params=params
    )
    response.raise_for_status()
    stats_url = response.json()
    if stats_url.get('error'):
        error_message = stats_url['error']['error_msg']
        raise requests.exceptions.HTTPError(error_message)

    return stats_url.get('response')


def shorten_link(token, link):
    shortening_api_url = 'https://api.vk.ru/method/utils.getShortLink'

    params = {
        "access_token": token,
        "url": link,
        "v": '5.199'
    }

    response = requests.get(
        shortening_api_url,
        params=params
    )
    response.raise_for_status()
    short_link = response.json()
    if short_link.get('error'):
        error_message = short_link['error']['error_msg']
        raise requests.exceptions.HTTPError(error_message)

    return short_link['response']['short_url']


def count_clicks(token, link):
    url_parts = urlparse(link)
    key = url_parts.path.replace('/', '')

    stats_api_url = 'https://api.vk.ru/method/utils.getLinkStats'

    params = {
        "access_token": token,
        "key": key,
        "interval": 'forever',
        "v": '5.199'
    }

    response = requests.get(
        stats_api_url,
        params=params
    )
    response.raise_for_status()
    stats_url = response.json()
    if stats_url.get('error'):
        error_message = stats_url['error']['error_msg']
        raise requests.exceptions.HTTPError(error_message)

    return stats_url['response']['stats'][0]['views']

def create_parser():
    parser = argparse.ArgumentParser()
    parser.add_argument ('link', nargs='?')

    return parser


def main():
    load_dotenv()
    token = os.environ["VK_TOKEN"]

    parser = create_parser()
    namespace = parser.parse_args()
    user_url = namespace.link

    try:
        if is_shorten_link(token, user_url):
            print(
                'Количество кликов по вашей ссылке:',
                count_clicks(token, user_url)
            )
        else:
            print('Сокращенная ссылка:', shorten_link(token, user_url))
    except requests.exceptions.HTTPError as e:
        print(f"Произошла ошибка: {e}")
    except IndexError:
        print('Количество кликов: 0')


if __name__ == '__main__':
    main()