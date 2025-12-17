import scrapy
from scrapy_playwright.page import PageMethod
from parsel import Selector
from sporty_scraper.items import SportyScraperItem


class SportySpiderSpider(scrapy.Spider):
    name = "sporty_spider"

    custom_settings = {
        "HTTP_PROXY": "https://scrapeops:734d1db2-da46-49e2-b96e-08db43fdd445@residential-proxy.scrapeops.io:8181?country=ng"
    }

    def start_requests(self):
        url = "https://www.sportybet.com"

        actions = [
            PageMethod('wait_for_selector', "#header > a:nth-child(2)"),
            PageMethod("click", "#header > a:nth-child(2)"),
            PageMethod('wait_for_selector', "div.sportList-title"),
            PageMethod('click', "div.sportList-title"),
            PageMethod('wait_for_selector', '#importMatch > div:nth-child(2) > div'),
        ]

        yield scrapy.Request(
            url,
            meta={
                "playwright": True,
                "playwright_page_methods": actions,
                "playwright_include_page": True,
                "errback": self.errback,
            },
            callback=self.parse_results
        )

    async def parse_results(self, response):
        page = response.meta["playwright_page"]
        html = await page.content()
        await page.close()

        sel = Selector(text=html)
        
        matches = sel.css('div.match-league')

        for match in matches:
            sporty_item = SportyScraperItem()

            sporty_item['country_league'] = match.css('span.text::text').get(),
            sporty_item['home'] = match.css('div.home-team::text').get(),
            sporty_item['away'] = match.css('div.away-team::text').get(),
            sporty_item['time'] = match.css('div.clock-time::text').get(),
            yield sporty_item

    async def errback(self, failure):
        page = failure.request.meta.get("playwright_page")
        if page:
            await page.close()
