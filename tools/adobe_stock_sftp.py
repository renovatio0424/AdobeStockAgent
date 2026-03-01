"""
Adobe Stock Contributor SFTP 업로드 도구.

Adobe Stock은 REST API 업로드를 지원하지 않습니다.
SFTP가 유일한 자동화 업로드 경로입니다.

SFTP 자격증명 발급 방법:
  1. https://contributor.stock.adobe.com 로그인
  2. 계정 아이콘 → Settings → FTP Settings
  3. FTP Host / Username / Password 확인
  4. .env의 ADOBE_STOCK_SFTP_* 변수에 설정

업로드 후 처리:
  - Adobe가 수 시간 내 자동으로 파일을 import
  - 메타데이터는 이미지에 임베드된 XMP에서 자동 추출
  - AI 생성 여부 체크박스는 웹에서 수동 확인 필요
    (Adobe Stock이 아직 XMP로 AI 플래그를 자동 인식하지 않음)
"""
import os
import paramiko
from config import (
    ADOBE_STOCK_SFTP_HOST,
    ADOBE_STOCK_SFTP_PORT,
    ADOBE_STOCK_SFTP_USER,
    ADOBE_STOCK_SFTP_PASSWORD,
    ADOBE_STOCK_SFTP_UPLOAD_DIR,
)


class AdobeStockSFTPError(Exception):
    pass


def upload_image(local_path: str) -> dict:
    """
    이미지를 Adobe Stock SFTP 서버에 업로드합니다.

    Returns:
        {
            "status": "uploaded" | "error",
            "remote_path": str,
            "message": str,
        }
    """
    if not ADOBE_STOCK_SFTP_HOST:
        raise AdobeStockSFTPError(
            "ADOBE_STOCK_SFTP_HOST가 설정되지 않았습니다. "
            ".env에 SFTP 자격증명을 입력하세요."
        )

    filename = os.path.basename(local_path)
    remote_path = f"{ADOBE_STOCK_SFTP_UPLOAD_DIR}/{filename}".replace("//", "/")

    transport = paramiko.Transport((ADOBE_STOCK_SFTP_HOST, ADOBE_STOCK_SFTP_PORT))
    try:
        transport.connect(
            username=ADOBE_STOCK_SFTP_USER,
            password=ADOBE_STOCK_SFTP_PASSWORD,
        )
        sftp = paramiko.SFTPClient.from_transport(transport)
        try:
            sftp.put(local_path, remote_path)
        finally:
            sftp.close()
    finally:
        transport.close()

    return {
        "status": "uploaded",
        "remote_path": remote_path,
        "message": f"업로드 완료: {filename} → {ADOBE_STOCK_SFTP_HOST}:{remote_path}",
    }
