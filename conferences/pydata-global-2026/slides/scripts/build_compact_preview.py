#!/usr/bin/env python3
"""Build a self-contained review copy without changing canonical slide sources."""
from pathlib import Path
from PIL import Image, ImageChops, ImageStat
import argparse
import base64
import hashlib
import io
import json
import re


ROOT = Path(__file__).resolve().parents[1]
IMAGE_SRC = re.compile(
    r'''(?P<lead><img\b[^>]*?\s)src=(?P<quote>["'])(?P<uri>data:image/[^"']+)(?P=quote)'''
)
DATA_ID = 'compact-preview-images'
REVIEW_QUALITY = 80
HYDRATE = '''<script id="compact-preview-hydration">
(() => {
  const payload = document.getElementById('compact-preview-images');
  const images = JSON.parse(payload.textContent);
  function hydrate(root) {
    root.querySelectorAll('img[data-preview-image]').forEach(img => {
      img.src = images[img.dataset.previewImage];
      img.removeAttribute('data-preview-image');
    });
    root.querySelectorAll('template').forEach(template => hydrate(template.content));
  }
  hydrate(document);
  payload.remove();
})();
</script>'''


def digest(data):
    return hashlib.sha256(data).hexdigest()


def image_copy(uri):
    """Compress large illustrations; pack smaller PNGs without changing pixels."""
    header, encoded = uri.split(',', 1)
    raw = base64.b64decode(encoded, validate=True)
    row = {'source_sha256': digest(raw), 'source_bytes': len(raw),
           'preview_bytes': len(raw), 'encoding': 'original'}
    if header != 'data:image/png;base64':
        return uri, row
    large = len(raw) >= 512_000
    with Image.open(io.BytesIO(raw)) as original:
        original.load()
        rgba = original.convert('RGBA')
        output = io.BytesIO()
        profile = {'icc_profile': original.info['icc_profile']} if original.info.get('icc_profile') else {}
        original.save(output, format='WEBP', quality=REVIEW_QUALITY if large else 75,
                      lossless=not large, method=4, exact=True, **profile)
        compressed = output.getvalue()
        with Image.open(io.BytesIO(compressed)) as check:
            restored = check.convert('RGBA')
            assert restored.size == rgba.size, 'Image dimensions changed'
            assert restored.getchannel('A').tobytes() == rgba.getchannel('A').tobytes(), 'Image transparency changed'
            if not large:
                assert restored.tobytes() == rgba.tobytes(), 'Lossless image pixels changed'
                row['pixels_identical'] = True
            difference = ImageStat.Stat(ImageChops.difference(rgba.convert('RGB'), restored.convert('RGB')))
            row['mean_channel_error'] = [round(value, 4) for value in difference.mean]
            assert max(difference.mean) < 5, 'Review image quality check failed'
        row['dimensions'] = list(rgba.size)
    if len(compressed) >= len(raw):
        return uri, row
    row.update(preview_bytes=len(compressed), encoding=f'webp-quality-{REVIEW_QUALITY}' if large else 'lossless-webp',
               preview_sha256=digest(compressed))
    return 'data:image/webp;base64,' + base64.b64encode(compressed).decode(), row


def build(source, target, receipt_path, max_bytes=5_000_000):
    assert source.resolve() != target.resolve(), 'Keep the full-quality source intact'
    original = source.read_bytes()
    page = original.decode()
    assert page.count('<script>') == 1, 'Expected the current deck control script'
    assert DATA_ID not in page, 'Input must be the full-quality deck'
    assets, source_uris, variants, rows = {}, {}, {}, []

    def replace(match):
        uri = match['uri']
        if uri not in variants:
            key = 'image-' + str(len(assets) + 1)
            preview, row = image_copy(uri)
            assets[key], source_uris[key], variants[uri] = preview, uri, key
            row.update(key=key, references=0)
            rows.append(row)
        key = variants[uri]
        rows[int(key.split('-')[1]) - 1]['references'] += 1
        return match['lead'] + 'data-preview-image=' + match['quote'] + key + match['quote']

    compact = IMAGE_SRC.sub(replace, page)
    # Reconstruct every original image attribute to prove all other markup,
    # notes, CSS and control code are byte-for-byte unchanged.
    restored = re.sub(
        r'''data-preview-image=(["'])(image-\d+)\1''',
        lambda match: 'src=' + match[1] + source_uris[match[2]] + match[1], compact)
    assert restored == page, 'Non-image deck content changed'
    payload = '<script type="application/json" id="' + DATA_ID + '">' + json.dumps(assets, separators=(',', ':')) + '</script>'
    delivery = payload + HYDRATE
    compact = compact.replace('<script>', delivery + '<script>', 1)
    encoded = compact.encode()
    assert len(encoded) < max_bytes, f'Compact preview exceeds {max_bytes:,}-byte budget: {len(encoded):,}'
    assert source.read_bytes() == original, 'Full-quality source changed during build'
    target.write_bytes(encoded)
    receipt = {
        'source': source.name, 'source_sha256': digest(original), 'source_bytes': len(original),
        'output': target.name, 'output_sha256': digest(encoded), 'output_bytes': len(encoded),
        'reduction_percent': round(100 * (1 - len(encoded) / len(original)), 2),
        'slides': len(re.findall(r'<section\b', page)),
        'image_references': sum(row['references'] for row in rows), 'unique_images': len(assets),
        'non_image_markup_css_notes_and_controls': 'byte-identical after restoring image attributes',
        'original_sources_and_full_quality_html': 'unchanged',
        'offline_resources': 'all image bytes remain embedded; no new external resources',
        'browser_preview_verified': False,
        'browser_limit': 'Existing local deck browser policy boundary retained; no alternate route attempted.',
        'images': rows,
    }
    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    receipt_path.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({key: value for key, value in receipt.items() if key != 'images'}, indent=2))
    return receipt


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=ROOT / 'pydata-shopping-agent-full.html')
    parser.add_argument('--output', type=Path, default=ROOT / 'pydata-shopping-agent-preview.html')
    parser.add_argument('--receipt', type=Path, default=ROOT / 'review/compact-preview/verification.json')
    args = parser.parse_args()
    build(args.source, args.output, args.receipt)
