import requests
import xml.etree.ElementTree as ET


class NewsTool:

    def get_latest_news(self, company_name):

        url = (
            f"https://news.google.com/rss/search?"
            f"q={company_name}+stock&hl=en-IN&gl=IN&ceid=IN:en"
        )

        try:

            response = requests.get(url)
            root = ET.fromstring(response.content)

            news_list = []

            for item in root.findall(".//item")[:5]:

                news_list.append(
                    {
                        "title": item.find("title").text,
                        "link": item.find("link").text
                    }
                )

            return news_list

        except Exception as e:

            return [{"error": str(e)}]