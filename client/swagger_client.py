import httpx

class SwaggerClient:
    def __init__(self, base_url: str):
        self.base_url = base_url

    async def get_schema_by_query(self, query: str) -> dict:
        """
        Fetch schema from Swagger API by query.
        Args:
            query: Search query string
        Returns:
            Schema dictionary
        """
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.base_url}/search?q={query}&limit=10")
            return response.json()


if __name__ == "__main__":
    import asyncio

    async def main():
        client = SwaggerClient("https://swagger.chotot.org/api")
        schema = await client.get_schema_by_query("ct-api-uni-rev")
        print(schema)

    asyncio.run(main())

