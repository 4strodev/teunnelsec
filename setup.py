#!/usr/bin/env python3
import subprocess
import ipaddress
from dataclasses import dataclass, field


@dataclass
class Peer:
    endpoint_host: str
    endpoint_port: str
    public_key: str


@dataclass
class DeviceConfig:
    device_name: str
    private_key: str
    public_key: str
    _address: str = field(repr=False)

    def __post_init__(self):
        self.address = self._address

    @property
    def address(self) -> str:
        return self._address

    @address.setter
    def address(self, value: str):
        try:
            ipaddress.IPv4Network(value, strict=False)
        except Exception:
            raise Exception("Invalid address. Use ipv4 CIDR")

        self._address = value


def gen_private_key() -> str:
    result = subprocess.run(
        ["wg", "genkey"],
        capture_output=True,
        text=True
    )

    return result.stdout.strip()


def gen_public_key(private_key: str) -> str:
    result = subprocess.run(
        ["wg", "pubkey"],
        input=private_key,
        capture_output=True,
        text=True
    )

    return result.stdout.strip()


def input_bool(message: str) -> bool:
    while True:
        option = input(message).strip().lower()
        if option in ['y', '', 'yes']:
            return True
        if option in ['n', 'no']:
            return False
        else:
            print("only 'y' or 'n'")


def get_peers() -> list[Peer]:
    peers: list[Peer] = []

    while input_bool("Add a peer? (Y/n): "):
        host = input("Host: ")
        port = input("Port: ")
        public_key = input("Public Key: ")

        peer = Peer(host, port, public_key)
        peers.append(peer)

    return peers


def main():
    device_name = input("device name: ")

    private_key = gen_private_key()
    public_key = gen_public_key(private_key)
    address = input("Device address: ")

    device_config = DeviceConfig(
        device_name, private_key, public_key, address)

    peers = get_peers()

    print(device_config, peers)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(e)
        exit(1)
