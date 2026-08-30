$feeds = [ordered]@{
    "コスメ" = "https://prtimes.jp/tv/beauty.xml"
    "ゲームソフト・ゲーミングデバイス" = "https://prtimes.jp/tv/game.xml"
    "カメラ・家電" = "https://prtimes.jp/tv/pc.xml"
    "釣り具・アウトドア" = "https://prtimes.jp/tv/sports.xml"
}

$results = @{}

Write-Host "=== 新商品ニュース自動収集ツール ==="

foreach ($category in $feeds.Keys) {
    Write-Host "[$category] の情報を取得中..."
    try {
        $rss = Invoke-RestMethod -Uri $feeds[$category] -UseBasicParsing
        $items = @()
        
        $count = 0
        if ($rss.rss.channel.item) {
            foreach ($item in $rss.rss.channel.item) {
                if ($count -ge 5) { break }
                
                $summary = $item.description
                if ($summary -and $summary.Length -gt 100) {
                    $summary = $summary.Substring(0, 100) + "..."
                }
                
                $items += @{
                    title = $item.title
                    link = $item.link
                    published = $item.pubDate
                    summary = $summary
                }
                $count++
            }
        }
        $results[$category] = $items
    }
    catch {
        Write-Host "  エラーが発生しました: $_"
        $results[$category] = @()
    }
}

$outputPath = "latest_products.json"
$results | ConvertTo-Json -Depth 5 | Out-File -FilePath $outputPath -Encoding UTF8

Write-Host "`n--- 取得完了！データは '$outputPath' に保存されました ---"

foreach ($category in $feeds.Keys) {
    Write-Host "`n■ $category"
    $items = $results[$category]
    if ($items.Count -eq 0) {
        Write-Host "  (ニュースが見つかりませんでした)"
    }
    else {
        $i = 1
        foreach ($item in $items) {
            Write-Host "  $i. $($item.title)"
            $i++
        }
    }
}
