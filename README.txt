Wild Rift Guide v132 手機版瀏覽優化｜更新產生工具

這不是直接覆蓋網站的 ZIP。它會從已確認的 GitHub v131 原始碼（commit 39589bbbacbf97a56e92d1f85573ea5e85c8517e）產生兩個完整更新檔，並核對 Git blob SHA，避免對錯誤版本套用修改。

Windows 操作：
1. 解壓縮此 ZIP，開啟解壓縮後的資料夾。
2. 在資料夾空白處右鍵開啟終端機，執行：py build_update.py
   若使用 macOS/Linux：python3 build_update.py
   須有 Python 3 與網路；也可將 GitHub 原始碼下載解壓後執行：py build_update.py "原始碼資料夾路徑"
3. 產生 wrguide-v132-replacement-files.zip。解壓縮後包含：
   assets/js/heroes.js
   pages/heroes.html
4. 確認 GitHub main 仍為同一原始碼版本後，將兩個檔案一起上傳到測試分支，核對後才合併 main。

變更：
手機版縮短頁首，英雄詳情隱藏重複列表篩選，裝備後直接顯示技能加點與優劣對局，詳細技能與版本歷史可收合。桌面版保留原視覺樣式，但攻略內容順序及收合方式同步改善。7.3g 資料不改動，首頁、ARAM、靜態分享頁、AdSense 程式不變。

注意：本工具不會登入 GitHub、不會部署，也不會變更 AdSense 設定。若原始檔 SHA 不符，工具停止且不覆蓋來源。先在測試分支檢查手機、桌面、返回列表、切換分路、搜尋、分享與收合。廣告需要在 AdSense 後台的排除區域設定處另外處理。
