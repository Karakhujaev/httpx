import json
import socket
from typing import List

# Creds
HOST = ""
PORT = 8080

STATUS_CODES = {
    200: "OK",
    201: "Created",
    400: "Bad Request",
    404: "Not Found",
    504: "Internal Server Error"
}

#Unified Memory
memory = {}


class Request:
    def __init__(self, method, path, version, headers = {}, body = {}):
        self.method = method
        self.path = path
        self.version = version
        self.headers = headers
        self.body = body
    
    def __str__(self):
        return f"Request({self.method} {self.path} /{self.version})"


def parse_request_line(request: str) -> tuple[str, str, str]:
    return request.split(" ")


def parse_headers(headers: List[str]) -> dict:
    parsed_headers = {}
    for header in headers:
        if ": " in header:
            key, val = header.split(": ")
            parsed_headers[key] = val
    
    return parsed_headers


def parse_body(body: str) -> dict:
    pass


def parse_request(req: str) -> Request:
    # splitting into parts
    parts = req.split("\r\n\r\n")
    request_header_line = parts[0]
    print(request_header_line)

    body = ""
    if len(parts) > 1:
        body = parts[1]

    parts_request_header_line = request_header_line.split("\r\n")

    # parsing
    method, path, version = parse_request_line(parts_request_header_line[0])
    headers = parse_headers(parts_request_header_line[1:])
    body = parse_body(body)
    return Request(method, path, version, headers, {})


def generate_response(request: Request, body: str, status_code: str) -> str:
    """
    HTTP/1.1 200 OK\r\n
    Content-Length: 2\r\n
    \r\n
    OK
    """
    resp = ["HTTP/1.1 200 OK\r\n"]
    content_length = len(body)
    for k, v in request.headers.items():
        resp.append(k + ": " + v + "\r\n")
    
    resp.append(f"Content-Type: text/html\r\n")
    resp.append(f"Content-Length: {content_length}\r\n\r\n")
    resp.append(body)
    return "".join(resp)


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        print("Listening on port http://127.0.0.1:8080")
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind((HOST, PORT))
        sock.listen(1)
        conn, addr = sock.accept()
        
        try:
            with conn:
                print(f"Connected with {addr}")

                while True:
                    try:
                        data = conn.recv(8192).decode()
                        request = parse_request(data)
                        print(request.method, request.headers)

                        resp = ""
                        if request.method == "GET":
                            data = memory.get(request.path, "Not Found")
                            resp = generate_response(request, f"<h1 style='color: green;'>{data}</h1>", "HTTP/1.1 200 OK\r\n")
                        
                        elif request.method == "POST":
                            body = json.loads(request.body)
                            memory[request.path] = body
                            resp = generate_response(request, "<h1 style='color: green;'>Created Successfully</h1>", "HTTP/1.1 201 Created\r\n")
                        
                        else:
                            resp = generate_response(request, "<h1 style='color: red;'>Deleted Successfully</h1>", "HTTP/1.1 200 OK\r\n")
                            del memory[request.path]

                        conn.sendall(resp.encode())
                    
                    except KeyboardInterrupt:
                        print("Client disconnected")
                        break
                        
                
        except ConnectionResetError:
            print("Failed to reset")

if __name__ == "__main__":
    main()
    