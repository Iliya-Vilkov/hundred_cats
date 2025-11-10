import aiohttp
import asyncio


async def test_cat_api():
    async with aiohttp.ClientSession() as session:
        try:
            response = await session.get('https://api.thecatapi.com/v1/images/search')
            print(f'Status: {response.status}')
            print(f'Content-Type: {response.headers.get("content-type", "")}')
      
            if response.status == 200:
                try:
                    data = await response.json()
                    print(f'JSON Response: {data}')
                except Exception as e:
                    text = await response.text()
                    print(f'Text Response: {text[:200]}...')
                    print(f'JSON Error: {e}')
            else:
                text = await response.text()
                print(f'Error Response: {text}')
        except Exception as e:
            print(f'Request Error: {e}')

if __name__ == '__main__':
    asyncio.run(test_cat_api())