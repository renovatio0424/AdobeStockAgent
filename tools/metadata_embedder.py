"""
이미지 파일에 XMP/IPTC 메타데이터를 임베드합니다.
Adobe Stock SFTP 업로드 전처리 단계로 사용합니다.

지원 형식:
  - PNG : iTXt 청크에 XMP 삽입 (Pillow PngInfo)
  - JPEG: APP1 마커에 XMP 삽입 (바이너리 직접 삽입)
"""
import io
from PIL import Image, PngImagePlugin


def _build_xmp(
    title: str,
    keywords: list[str],
    description: str,
    category: str,
    is_ai_generated: bool,
) -> str:
    kw_items = "\n".join(f"          <rdf:li>{kw}</rdf:li>" for kw in keywords)
    ai_flag = "true" if is_ai_generated else "false"
    return f"""<?xpacket begin="\xef\xbb\xbf" id="W5M0MpCehiHzreSzNTczkc9d"?>
<x:xmpmeta xmlns:x="adobe:ns:meta/">
  <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
    <rdf:Description rdf:about=""
      xmlns:dc="http://purl.org/dc/elements/1.1/"
      xmlns:photoshop="http://ns.adobe.com/photoshop/1.0/"
      xmlns:xmp="http://ns.adobe.com/xap/1.0/"
      xmlns:plus="http://ns.useplus.org/ldf/xmp/1.0/">
      <dc:title>
        <rdf:Alt>
          <rdf:li xml:lang="x-default">{title}</rdf:li>
        </rdf:Alt>
      </dc:title>
      <dc:description>
        <rdf:Alt>
          <rdf:li xml:lang="x-default">{description}</rdf:li>
        </rdf:Alt>
      </dc:description>
      <dc:subject>
        <rdf:Bag>
{kw_items}
        </rdf:Bag>
      </dc:subject>
      <photoshop:Category>{category}</photoshop:Category>
      <xmp:CreatorTool>FLUX Dev (Replicate) — AI Generated</xmp:CreatorTool>
      <plus:ModelReleaseStatus>MR-NON</plus:ModelReleaseStatus>
      <xmp:AIGeneratedContent>{ai_flag}</xmp:AIGeneratedContent>
    </rdf:Description>
  </rdf:RDF>
</x:xmpmeta>
<?xpacket end="w"?>"""


def _embed_xmp_png(image_path: str, xmp: str) -> str:
    """PNG: iTXt 청크에 XMP 삽입 후 덮어쓰기."""
    with Image.open(image_path) as img:
        meta = PngImagePlugin.PngInfo()
        meta.add_itxt("XML:com.adobe.xmp", xmp)
        img.save(image_path, pnginfo=meta)
    return image_path


def _embed_xmp_jpeg(image_path: str, xmp: str) -> str:
    """JPEG: APP1 XMP 마커 삽입 후 덮어쓰기."""
    xmp_bytes = b"http://ns.adobe.com/xap/1.0/\x00" + xmp.encode("utf-8")
    marker = b"\xff\xe1"
    seg_len = len(xmp_bytes) + 2
    app1_seg = marker + seg_len.to_bytes(2, "big") + xmp_bytes

    with open(image_path, "rb") as f:
        data = f.read()

    # SOI(2바이트) 직후에 삽입
    new_data = data[:2] + app1_seg + data[2:]
    with open(image_path, "wb") as f:
        f.write(new_data)
    return image_path


def embed_metadata(
    image_path: str,
    title: str,
    keywords: list[str],
    category: str = "",
    description: str = "",
    is_ai_generated: bool = True,
) -> str:
    """이미지에 XMP 메타데이터 임베드. 원본 파일을 수정하고 경로 반환."""
    xmp = _build_xmp(
        title=title,
        keywords=keywords,
        description=description or title,
        category=category,
        is_ai_generated=is_ai_generated,
    )
    lower = image_path.lower()
    if lower.endswith(".png"):
        return _embed_xmp_png(image_path, xmp)
    elif lower.endswith((".jpg", ".jpeg")):
        return _embed_xmp_jpeg(image_path, xmp)
    else:
        # 그 외 형식은 메타데이터 없이 그대로 반환
        return image_path
