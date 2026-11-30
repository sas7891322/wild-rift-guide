from pathlib import Path
R=Path(__file__).resolve().parents[1]
p=R/'scripts/validate-release-v127.py'
s=p.read_text().replace('7.3f','7.3g').replace('v127','v130')
(R/'scripts/validate-release-v130.py').write_text(s)
p=R/'scripts/verify-indexing-v128.py';s=p.read_text().replace('== 35','== 36').replace("'sitemapUrls': 35","'sitemapUrls': 36").replace('generate-rift-readable-v127','generate-rift-readable-v130')
(R/'scripts/verify-indexing-v130.py').write_text(s)
p=R/'scripts/sync-sitemaps-v127.py';s=p.read_text().replace('v127','v130').replace("DATE='2026-11-13'","DATE='2026-11-30'").replace("'/pages/review-7-3f.html'","'/pages/review-7-3f.html','/pages/review-7-3g.html'")
(R/'scripts/sync-sitemaps-v130.py').write_text(s)
