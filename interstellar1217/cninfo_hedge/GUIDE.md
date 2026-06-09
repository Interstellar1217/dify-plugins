# CNInfo Hedge Crawler - Dify Plugin Guide

## Overview
This plugin searches hedge-related announcements from CNInfo (巨潮资讯网), China's official listed company information disclosure platform.

## Tools

### Search Hedge Announcements
Search for hedge-related announcements by keyword, date range, and pagination.

**Parameters:**
- `keyword` (string, default: "套期保值"): Keyword to search in announcement titles
- `start_date` (string, optional, format: YYYY-MM-DD): Start date filter
- `end_date` (string, optional, format: YYYY-MM-DD): End date filter
- `max_pages` (number, default: 1, max: 10): Number of result pages (30 items per page)

**Output:**
```json
{
  "success": true,
  "total": 30,
  "announcements": [
    {
      "announcementId": "1234567890",
      "secCode": "300001",
      "secName": "公司名称",
      "title": "公告标题",
      "publishTime": "2025-12-31",
      "adjunctUrl": "/finalpage/2025-12-31/123456.PDF",
      "pdfUrl": "https://static.cninfo.com.cn/finalpage/2025-12-31/123456.PDF"
    }
  ]
}
```

## Development

### Prerequisites
- Python 3.12+
- Dify CLI v0.6.1+

### Local Testing
```bash
cd dify_plugin/cninfo_hedge
pip install -r requirements.txt
python -c "from tools.search_announcements import SearchAnnouncementsTool; tool = SearchAnnouncementsTool.from_credentials(credentials={}); print(list(tool._invoke({'keyword': '套期保值', 'max_pages': 1})))"
```

### Package
```bash
dify plugin package ./cninfo_hedge
```

### Publish to Marketplace
1. Fork the [Dify Marketplace](https://github.com/langgenius/dify-plugins) repository
2. Copy the packaged `.difypkg` file to the appropriate directory
3. Submit a Pull Request
