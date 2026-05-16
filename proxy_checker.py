import requests
import concurrent.futures
import time
from typing import List, Tuple, Dict, Optional
import argparse
import json

class ProxyChecker:
    def __init__(self, timeout: int = 5, test_url: str = "http://httpbin.org/ip"):
        """
        Инициализация проверяльщика прокси
        
        Args:
            timeout: Таймаут для запросов
            test_url: URL для проверки (по умолчанию http://httpbin.org/ip)
        """
        self.timeout = timeout
        self.test_url = test_url
        self.session = requests.Session()
        
    def check_proxy(self, proxy: str) -> Tuple[bool, Optional[Dict], float]:
        """
        Проверяет один прокси
        
        Args:
            proxy: Строка прокси в формате protocol://ip:port или ip:port
            
        Returns:
            Tuple: (работает ли, информация о прокси, время ответа)
        """
        proxy_dict = self._parse_proxy(proxy)
        start_time = time.time()
        
        try:
            response = self.session.get(
                self.test_url,
                proxies=proxy_dict,
                timeout=self.timeout
            )
            response_time = time.time() - start_time
            
            if response.status_code == 200:
                # Проверяем, что прокси действительно использовался
                response_data = response.json()
                return True, {
                    'proxy': proxy,
                    'response_time': round(response_time, 2),
                    'ip': response_data.get('origin', 'Unknown'),
                    'protocol': list(proxy_dict.keys())[0] if proxy_dict else 'http'
                }, response_time
            else:
                return False, None, response_time
                
        except requests.exceptions.ConnectTimeout:
            return False, None, self.timeout
        except requests.exceptions.ReadTimeout:
            return False, None, self.timeout
        except requests.exceptions.ProxyError:
            return False, None, 0
        except requests.exceptions.ConnectionError:
            return False, None, 0
        except Exception as e:
            return False, None, 0
    
    def _parse_proxy(self, proxy: str) -> Dict[str, str]:
        """
        Парсит строку прокси в формат для requests
        
        Args:
            proxy: Строка прокси
            
        Returns:
            Dict: Словарь для параметра proxies в requests
        """
        # Если указан протокол
        if '://' in proxy:
            protocol, address = proxy.split('://', 1)
        else:
            protocol = 'http'
            address = proxy
        
        # Добавляем протокол, если его нет
        if protocol not in ['http', 'https', 'socks4', 'socks5']:
            # Если протокол не указан или указан неправильно, пробуем оба
            return {
                'http': f'http://{address}',
                'https': f'http://{address}'  # Для HTTPS часто используется HTTP прокси
            }
        
        # Формируем правильный формат для requests
        if protocol in ['http', 'https']:
            return {
                'http': f'http://{address}',
                'https': f'http://{address}'
            }
        elif protocol in ['socks4', 'socks5']:
            # Для SOCKS прокси нужно установить библиотеку: pip install PySocks
            return {
                'http': f'socks5://{address}',
                'https': f'socks5://{address}'
            }
    
    def check_proxies_from_file(self, filepath: str, max_workers: int = 10) -> List[Dict]:
        """
        Проверяет прокси из файла
        
        Args:
            filepath: Путь к файлу с прокси
            max_workers: Количество потоков
            
        Returns:
            List: Список работающих прокси с информацией
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            proxies = [line.strip() for line in f if line.strip()]
        
        return self.check_proxies_list(proxies, max_workers)
    
    def check_proxies_list(self, proxies: List[str], max_workers: int = 10) -> List[Dict]:
        """
        Проверяет список прокси
        
        Args:
            proxies: Список строк прокси
            max_workers: Количество потоков
            
        Returns:
            List: Список работающих прокси с информацией
        """
        working_proxies = []
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_proxy = {
                executor.submit(self.check_proxy, proxy): proxy 
                for proxy in proxies
            }
            
            for future in concurrent.futures.as_completed(future_to_proxy):
                proxy = future_to_proxy[future]
                try:
                    is_working, proxy_info, response_time = future.result()
                    if is_working and proxy_info:
                        working_proxies.append(proxy_info)
                        print(f"✓ {proxy} - Работает ({response_time:.2f} сек)")
                    else:
                        print(f"✗ {proxy} - Не работает")
                except Exception as e:
                    print(f"✗ {proxy} - Ошибка: {e}")
        
        return working_proxies
    
    def save_results(self, working_proxies: List[Dict], output_file: str = 'working_proxies.json'):
        """
        Сохраняет результаты в файл
        
        Args:
            working_proxies: Список работающих прокси
            output_file: Имя выходного файла
        """
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(working_proxies, f, indent=2, ensure_ascii=False)
        print(f"\nРезультаты сохранены в {output_file}")
    
    def print_statistics(self, all_proxies: List[str], working_proxies: List[Dict]):
        """
        Выводит статистику проверки
        
        Args:
            all_proxies: Все прокси для проверки
            working_proxies: Работающие прокси
        """
        print(f"\n{'='*50}")
        print("СТАТИСТИКА ПРОВЕРКИ:")
        print(f"{'='*50}")
        print(f"Всего прокси: {len(all_proxies)}")
        print(f"Работающих: {len(working_proxies)}")
        print(f"Процент рабочих: {(len(working_proxies)/len(all_proxies)*100):.1f}%")
        
        if working_proxies:
            print(f"\nСамые быстрые прокси:")
            sorted_proxies = sorted(working_proxies, key=lambda x: x['response_time'])
            for i, proxy in enumerate(sorted_proxies[:5], 1):
                print(f"{i}. {proxy['proxy']} - {proxy['response_time']} сек")


def main():
    parser = argparse.ArgumentParser(description='Проверка прокси-серверов')
    parser.add_argument('--file', '-f', help='Файл с прокси (по одной на строку)')
    parser.add_argument('--proxy', '-p', help='Один прокси для проверки')
    parser.add_argument('--threads', '-t', type=int, default=20, 
                       help='Количество потоков (по умолчанию: 20)')
    parser.add_argument('--timeout', '-to', type=int, default=5,
                       help='Таймаут в секундах (по умолчанию: 5)')
    parser.add_argument('--output', '-o', default='working_proxies.json',
                       help='Выходной файл (по умолчанию: working_proxies.json)')
    parser.add_argument('--test-url', '-u', default='http://httpbin.org/ip',
                       help='URL для тестирования (по умолчанию: http://httpbin.org/ip)')
    
    args = parser.parse_args()
    
    # Инициализация проверяльщика
    checker = ProxyChecker(timeout=args.timeout, test_url=args.test_url)
    
    if args.proxy:
        # Проверка одного прокси
        print(f"Проверка прокси: {args.proxy}")
        is_working, proxy_info, response_time = checker.check_proxy(args.proxy)
        
        if is_working:
            print(f"\n✓ Прокси работает!")
            print(f"IP: {proxy_info['ip']}")
            print(f"Время ответа: {proxy_info['response_time']} сек")
            print(f"Протокол: {proxy_info['protocol']}")
        else:
            print(f"\n✗ Прокси не работает")
            
    elif args.file:
        # Проверка прокси из файла
        print(f"Загрузка прокси из файла: {args.file}")
        working_proxies = checker.check_proxies_from_file(args.file, max_workers=args.threads)
        
        # Вывод статистики
        with open(args.file, 'r', encoding='utf-8') as f:
            all_proxies = [line.strip() for line in f if line.strip()]
        
        checker.print_statistics(all_proxies, working_proxies)
        
        # Сохранение результатов
        if working_proxies:
            checker.save_results(working_proxies, args.output)
        
    else:
        print("Укажите файл с прокси или один прокси для проверки")
        print("Примеры использования:")
        print("  python proxy_checker.py -f proxies.txt")
        print("  python proxy_checker.py -p http://123.45.67.89:8080")


if __name__ == "__main__":
    main()