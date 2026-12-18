# WRGuide 8.0 Alpha 1｜2026-12-18
基準 main 823e988，7.3h v133。正式站維持原狀。根目錄 vercel.json 維持原樣。獨立測試專案只發布 v8/ 內容，使用其中的 vercel.json。不得直接匯入 main 上線。
## 已盤點
一般模式 204 筆加 hwei-profile.json，依 baseId 和 roleId 分流。標準 ARAM 144 筆，各自有 aaaAram，另有 151 筆增幅裝置。items-7.3.json 177 筆，英雄頁也讀 items.json。符文 54、召喚師技能 9。
## 決策
保留靜態網址。由轉換腳本讀取原始 JSON，輸出搜尋摘要和依模式、英雄、位置分檔的攻略。主題與版型分離。開發期間 main 為資料來源，記錄差異後重建，不以舊快照回寫。
## 待驗證
獨立 Vercel 專案與網址、回應標頭、手機操作、網路請求。確認後才進 Alpha 2。Beta 核對兩份 Sitemap、canonical、分享連結、廣告、驗證檔、舊域名轉址及政策頁。正式切換須取得站主確認。

## Alpha 1 驗證紀錄
測試站 https://wrguide-v8-development.vercel.app/ 以五個靜態檔案獨立部署，未連結 GitHub。已確認頁面 noindex、無腳本、三個模式可展開。HTTP 回應有 X-Robots-Tag，robots.txt 禁止抓取。
本機 Chromium 模擬 320×568、390×844、430×932、768×1024、1440×900，三個模式均能展開、三個導覽錨點均可點按，未發現水平溢出或頁尾遮擋。尚未驗證 iOS Safari 實機。
已從 main 建立遠端 v8-development，檢查原專案是否自動產生 Preview，測試站只發布 v8/。勿將正式站根目錄當作測試站發布。正式站未修改。
