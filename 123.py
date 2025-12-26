import asyncio
import aioconsole

ENC = "utf-8"

class NetSimCLI:
    def __init__(self, listen=None, connect=None):
        self.listen = listen
        self.connect = connect
        self.server = None
        self.incoming = {}
        self.outbound = None

    async def start(self):
        if self.listen:
            host, port = self.listen
            self.server = await asyncio.start_server(self.handle_client, host, port)
            print(f"[LISTENING] {host}:{port}")

        if self.connect:
            await self.connect_outbound(*self.connect)

        asyncio.create_task(self.user_input())
        await asyncio.Event().wait()  # run forever

    async def handle_client(self, reader, writer):
        addr = writer.get_extra_info("peername")
        self.incoming[addr] = (reader, writer)
        print(f"[INCOMING CONNECT] {addr}")
        asyncio.create_task(self.reader_task(addr, reader))

    async def reader_task(self, addr, reader):
        try:
            while not reader.at_eof():
                msg = (await reader.readline()).decode(ENC).rstrip()
                if msg:
                    print(f"\n[RX {addr}] {msg}")
        except:
            pass
        finally:
            print(f"[DISCONNECTED] {addr}")
            self.incoming.pop(addr, None)

    async def connect_outbound(self, host, port):
        try:
            r, w = await asyncio.open_connection(host, port)
            self.outbound = (r, w)
            print(f"[CONNECTED OUT] {host}:{port}")
            asyncio.create_task(self.reader_task("OUTBOUND", r))
        except Exception as e:
            print(f"[ERROR] Failed to connect outbound: {e}")

    async def send(self, msg):
        msg += "\n"
        if self.outbound:
            _, w = self.outbound
            w.write(msg.encode(ENC))
            await w.drain()
        for _, (r, w) in self.incoming.items():
            w.write(msg.encode(ENC))
            await w.drain()

    async def user_input(self):
        while True:
            cmd = await aioconsole.ainput("> ")
            cmd = cmd.strip()

            if cmd.startswith("/connect"):
                _, hp = cmd.split()
                h, p = hp.split(":")
                await self.connect_outbound(h, int(p))

            elif cmd == "/list":
                print("Outbound:", bool(self.outbound))
                print("Incoming:", list(self.incoming.keys()))

            elif cmd in ("/quit", "/exit"):
                print("Exiting...")
                asyncio.get_event_loop().stop()

            else:
                await self.send(cmd)


# ----------- MAIN ------------

import argparse

def parse_hp(s):
    h, p = s.split(":")
    return h, int(p)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--listen", "-l")
    ap.add_argument("--connect", "-c")
    args = ap.parse_args()

    listen = parse_hp(args.listen) if args.listen else None
    connect = parse_hp(args.connect) if args.connect else None

    app = NetSimCLI(listen=listen, connect=connect)
    asyncio.run(app.start())
