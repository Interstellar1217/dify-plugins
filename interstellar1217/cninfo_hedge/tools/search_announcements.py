import json
import random
import time
from collections.abc import Generator
from typing import Any, Optional

from curl_cffi.requests import Session
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

BASE_URL = "https://www.cninfo.com.cn"
STATIC_URL = "https://static.cninfo.com.cn"
LIST_API = f"{BASE_URL}/new/hisAnnouncement/query"
PDF_DOWNLOAD_URL = f"{BASE_URL}/new/pdfDownLoad"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
    "Origin": BASE_URL,
    "Referer": f"{BASE_URL}/new/commonUrl/pageOfSearch?url=disclosure/list/search&keywords=%E5%A5%97%E6%9C%9F%E4%BF%9D%E5%80%BC",
}

PAGE_SIZE = 30
MIN_DELAY = 1.0
MAX_DELAY = 3.0


class SearchAnnouncementsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        keyword = tool_parameters.get("keyword", "套期保值")
        start_date = tool_parameters.get("start_date")
        end_date = tool_parameters.get("end_date")
        max_pages = tool_parameters.get("max_pages", 1)

        try:
            max_pages = int(max_pages)
        except (ValueError, TypeError):
            yield self.create_json_message({
                "success": False,
                "total": 0,
                "announcements": [],
                "error": "max_pages must be an integer",
            })
            return

        if max_pages < 1:
            max_pages = 1
        elif max_pages > 10:
            max_pages = 10

        session = Session(impersonate="chrome136")
        session.headers.update(HEADERS)

        try:
            announcements = []

            for page_num in range(1, max_pages + 1):
                data = self._fetch_page(session, keyword, page_num, start_date, end_date)
                if not data:
                    break

                page_anns = self._parse_announcements(data)
                announcements.extend(page_anns)

                time.sleep(self._random_delay())

            for ann in announcements:
                ann["pdfUrl"] = self._generate_pdf_url(ann["announcementId"], ann.get("adjunctUrl"))

            result = {
                "success": True,
                "total": len(announcements),
                "announcements": announcements,
            }

            yield self.create_json_message(result)

        except Exception as e:
            yield self.create_json_message({
                "success": False,
                "total": 0,
                "announcements": [],
                "error": str(e),
            })

        finally:
            session.close()

    def _fetch_page(
        self,
        session: Session,
        keyword: str,
        page_num: int,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> Optional[dict]:
        params = {
            "pageNum": page_num,
            "pageSize": PAGE_SIZE,
            "column": "szse",
            "tabName": "fulltext",
            "plate": "",
            "stock": "",
            "searchkey": keyword,
            "secid": "",
            "category": "",
            "trade": "",
            "seDate": "",
            "sortName": "nothing",
            "sortType": "",
            "isHLtitle": "true",
        }

        if start_date and end_date:
            params["seDate"] = f"{start_date}~{end_date}"

        try:
            response = session.post(LIST_API, data=params, timeout=30)
            if response.status_code != 200 or not response.text:
                return None
            data = response.json()
            if not data or "announcements" not in data:
                return None
            return data
        except Exception:
            return None

    def _parse_announcements(self, data: dict) -> list[dict]:
        announcements = []
        for item in data.get("announcements", []):
            try:
                raw_title = item.get("announcementTitle", "") or ""
                clean_title = raw_title.replace("<em>", "").replace("</em>", "")

                sec_code_raw = item.get("secCode", "")
                sec_code = str(sec_code_raw).zfill(6) if sec_code_raw else ""

                announcement = {
                    "announcementId": str(item.get("announcementId", "")),
                    "secCode": sec_code,
                    "secName": item.get("secName", ""),
                    "title": clean_title,
                    "publishTime": str(item.get("announcementTime", "")),
                    "adjunctUrl": item.get("adjunctUrl", ""),
                }

                if announcement["announcementId"]:
                    announcements.append(announcement)
            except Exception:
                continue

        return announcements

    def _generate_pdf_url(self, announcement_id: str, adjunct_url: Optional[str] = None) -> str:
        if adjunct_url:
            if adjunct_url.startswith("http"):
                return adjunct_url
            path = adjunct_url if adjunct_url.startswith("/") else f"/{adjunct_url}"
            return f"{STATIC_URL}{path}"
        return f"{PDF_DOWNLOAD_URL}?announcementId={announcement_id}&flag=pdf"

    def _random_delay(self) -> float:
        return random.uniform(MIN_DELAY, MAX_DELAY)
