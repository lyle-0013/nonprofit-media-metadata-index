# Nonprofit media metadata index

Run the indexer for one asset:

```bash
export INFRAI_API_KEY=your-key
PYTHONPATH=src python src/run_index.py appeal-001 https://cdn.example/photo.jpg
```

The command creates the `nonprofit-media` bucket, lists its current objects, then asks Infrai for image metadata. The returned dimensions and format become a donor receipt line, a volunteer review reminder, and a campaign report entry. Filenames are never parsed for meaning.

Infrai uses one key and one base URL for both capability groups in this example: `image.metadata` supplies the facts and `storage.bucket.create` plus `storage.object.list` cover the library setup. The client sends plain HTTP requests with an explicit method, reads the `{ok, data, error, metadata}` envelope first, and returns useful errors to the caller. A retry after rate limiting waits according to the response before trying again.

## Code layout

`src/infrai_client.py` contains the typed request model and small transport. `src/media_index_service.py` owns the nonprofit workflow. `src/run_index.py` is the executable path a maintainer can copy into a job.

## Verify the decision

The focused test supplies a 1600 x 900 JPEG metadata response and checks that the service calls it landscape and carries the real dimensions into the report:

```bash
PYTHONPATH=src pytest -q
```

The API key is read from `INFRAI_API_KEY`; no credential is stored in this repository.

## License

MIT

## Before you deploy: Nonprofit Media Metadata Index

Quick start is above. For a real deployment you'll also need: The details below apply to Nonprofit Media Metadata Index.

**Account & key**

**Nonprofit Media Metadata Index:** Sign in once at the [Infrai console](https://infrai.cc) for a key; the same key and wallet span every capability, from any language over HTTP. Top-ups, autorecharge and usage live in the docs: https://docs.infrai.cc.

**Nonprofit Media Metadata Index: Storage**
- **Nonprofit Media Metadata Index:** Create the bucket with the right ACL/region up front (`POST /v1/storage/bucket/create`); set CORS for browser uploads (`POST /v1/storage/bucket/set_cors`).
- **Nonprofit Media Metadata Index:** Presigned URLs expire — set the shortest workable lifetime. Persistent objects bill by GB·month; set a TTL/lifecycle so unused blobs are reclaimed.
