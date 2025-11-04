from scrapy.crawler import CrawlerProcess
from scrapy.settings import Settings
from quotes.spiders.quotes_spider import QuotesSpider
from quotes import settings as project_settings

if __name__ == '__main__':
    # Создаем объект настроек Scrapy
    settings = Settings()
    settings.setmodule(project_settings)  # Загружаем настройки из модуля quotes.settings

    # Создаем процесс с корректными настройками
    process = CrawlerProcess(settings=settings)
    process.crawl(QuotesSpider)
    process.start()