import asyncio
import http.server

file_mappings = {
    "/": "/home/chino/Documents/ideen/membership_site/main_site.html",
    "/create_2.html": "/home/chino/Documents/ideen/membership_site/create_2.html",
    "/favicon.ico": "/home/chino/Documents/ideen/membership_site/favicon.ico"
}

class MyHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Content-Type", "text/html; charset=utf-8")
        super().end_headers()

    async def do_GET(self):
        if self.path in file_mappings:
            file_path = file_mappings[self.path]
            self.send_response(200)
            self.end_headers()
            with open(file_path, "rb") as file:
                await self.write_file(file)

        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'File not found')

    async def write_file(self, file):
        chunk_size = 8192
        while True:
            data = file.read(chunk_size)
            if not data:
                break
            self.wfile.write(data)
            await asyncio.sleep(0)

async def main():
    server = http.server.HTTPServer(("[2a02:8070:6388:8860:c787:877b:2d91:dcb1]", 44800), MyHandler)
    await server.serve_forever()

if __name__ == '__main__':
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main())
