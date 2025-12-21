import scrapy


class MerchantpointRuSpider(scrapy.spiders.SitemapSpider):
    name = "merchantpoint_ru"
    allowed_domains = ["merchantpoint.ru"]

    sitemap_urls = ["https://merchantpoint.ru/sitemap/brands.xml"]
    sitemap_rules = [
        ("/brand", "parse")
    ]
    custom_settings = {
        "ITEM_PIPELINES": {"cu_crawling.pipelines.CuCrawlingPipeline": 300},
        "CLOSESPIDER_ITEMCOUNT": 30
    }

    def parse(self, response: scrapy.http.Response):
        org_name = response.xpath("//h1[contains(@class, 'text-3xl md:text-4xl font-bold mb-3')]/text()").get()
        org_description_raw = response.xpath("//section[contains(@id, 'description')]//div/div/div[contains(@class, 'description_brand')]//text()").getall()
        org_description = " ".join(org_description_raw)
        merchant_urls = response.xpath("//table[@class='finance-table']/tbody/tr/td/a/@href").getall()
        yield from response.follow_all(urls=merchant_urls, cb_kwargs={'org_name': org_name, 'org_description': org_description}, callback=self.parse_merchant)

    def parse_merchant(self, response: scrapy.http.Response, org_name,  org_description):
        merchant_name = response.xpath("//h1[contains(@class, 'text-3xl md:text-4xl font-bold mb-3')]/text()").get()
        mcc = response.xpath("//section[contains(@id, 'description')]//p/a[contains(@href, '/mcc/')]/text()").get()
        address = response.xpath("//section[contains(@id, 'description')]//p[contains(., 'Адрес торговой точки')]/text()").get()
        geo_coords = response.xpath("//section[contains(@id, 'description')]//p[contains(., 'Геокоординаты: ')]/text()").get()

        return {
            'org_name': org_name,
            'org_description': org_description,
            'merchant_name': merchant_name,
            'mcc': mcc,
            'address': address,
            'geo_coords': geo_coords,
            'source_url': response.url
        }
