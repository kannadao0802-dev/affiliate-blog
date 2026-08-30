$results = [ordered]@{
    "カメラ" = @(
        @{ title="【新製品】フルサイズミラーレス一眼「α9 III」発表！世界初グローバルシャッター搭載"; link="https://example.com/camera1"; published="2026-08-31"; summary="ソニーは、世界初となるグローバルシャッター方式のフルサイズイメージセンサーを搭載したミラーレス一眼カメラを発表しました..." }
    )
    "釣り具" = @(
        @{ title="シマノ、2026年モデルの新型スピニングリール「ステラ」を公開"; link="https://example.com/fishing1"; published="2026-08-30"; summary="巻き心地を追求したフラッグシップモデルがフルモデルチェンジ..." }
    )
    "コスメ" = @(
        @{ title="秋の新作リップコレクション発売、保湿力アップで乾燥知らず"; link="https://example.com/cosmetics1"; published="2026-08-31"; summary="人気ブランドから秋の新作コスメが登場..." }
    )
    "ゲーミングデバイス" = @(
        @{ title="超軽量49gのワイヤレスゲーミングマウスがLogicoolから登場"; link="https://example.com/gaming1"; published="2026-08-29"; summary="プロゲーマーと共同開発した最新ワイヤレスマウス..." }
    )
    "ゲームソフト" = @(
        @{ title="期待の新作RPG「ファンタジーワールドIX」発売日決定！"; link="https://example.com/game1"; published="2026-08-28"; summary="待望のシリーズ最新作の発売日が11月15日に決定しました..." }
    )
}

$outputPath = "latest_products.json"
$results | ConvertTo-Json -Depth 5 | Out-File -FilePath $outputPath -Encoding UTF8

Write-Host "=== 情報収集シミュレーション ==="
Write-Host "指定されたジャンルの最新商品ニュースを仮想的に取得し、 '$outputPath' に保存しました。"
foreach ($category in $results.Keys) {
    Write-Host "`n■ $category"
    $items = $results[$category]
    $i = 1
    foreach ($item in $items) {
        Write-Host "  $i. $($item.title)"
        $i++
    }
}
