from cryptography.hazmat.primitives import serialization
from django.core.management.base import BaseCommand
from py_vapid import Vapid02
from py_vapid.utils import b64urlencode, num_to_bytes


class Command(BaseCommand):
    help = "Generate a VAPID key pair for Web Push and print the .env values."

    def handle(self, *args, **options):
        vapid = Vapid02()
        vapid.generate_keys()

        private_value = vapid.private_key.private_numbers().private_value
        private_b64 = b64urlencode(num_to_bytes(private_value, 32))

        public_raw = vapid.public_key.public_bytes(
            encoding=serialization.Encoding.X962,
            format=serialization.PublicFormat.UncompressedPoint,
        )
        public_b64 = b64urlencode(public_raw)

        self.stdout.write("Add these to your .env:\n")
        self.stdout.write(f"VAPID_PRIVATE_KEY={private_b64}")
        self.stdout.write(f"VAPID_PUBLIC_KEY={public_b64}")
        self.stdout.write(f"VITE_VAPID_PUBLIC_KEY={public_b64}")
