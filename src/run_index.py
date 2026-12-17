import argparse
import json

from infrai_client import InfraiClient
from media_index_service import index_media, prepare_storage


def main() -> None:
    parser = argparse.ArgumentParser(description="Index one nonprofit media asset")
    parser.add_argument("asset_id")
    parser.add_argument("image_ref", help="An image URL or Infrai image reference")
    parser.add_argument("--bucket", default="nonprofit-media")
    args = parser.parse_args()
    client = InfraiClient()
    objects = prepare_storage(client, args.bucket)
    record = index_media(args.asset_id, args.image_ref, client)
    print(json.dumps({"storage_items": objects, "record": record.__dict__}, indent=2))


if __name__ == "__main__":
    main()
