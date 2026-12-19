# WRGuide Beta 17 測試站

既有專案 `wrguide-v8-development` 追蹤 `v8-development`。測試網址為 https://wrguide-v8-development.vercel.app/ 。

Vercel 根目錄設為 `v8`。該目錄內的 `vercel.json` 指定 `python3 build_beta17.py`，輸出至 `beta17-site`。建置會檢查壓縮檔 SHA-256、檔案數、版本標記及禁止索引設定。

本機驗證時，在乾淨的儲存庫根目錄執行 `python3 v8/build_beta17.py`。若輸出目錄非空，請先保存舊成品並移至其他目錄。

更新版本時，請同步更新成品、建置腳本的檔名及驗證資訊，以及測試站的建置設定。推送後查看測試專案的 Git 提交編號和 Ready 狀態，再從測試網址檢查版本、連招、對線及出裝。正式站繼續追蹤 `main`。
