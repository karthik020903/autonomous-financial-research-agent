from app.tools.news_tool import NewsTool


def main():

    news_tool = NewsTool()

    news = news_tool.get_latest_news("NVIDIA")

    for i, article in enumerate(news, start=1):

        print(f"\nNews {i}")
        print("-" * 50)

        print("Title:", article.get("title"))
        print("Link :", article.get("link"))


if __name__ == "__main__":
    main()