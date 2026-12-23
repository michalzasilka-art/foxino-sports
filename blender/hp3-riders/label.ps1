# writes the captions of labels.json onto the sheet: label.ps1 <picture.png> <labels.json> <out.png>
param($pic, $labels, $out)
Add-Type -AssemblyName System.Drawing
$src = [System.Drawing.Image]::FromFile($pic); $b = New-Object System.Drawing.Bitmap $src; $src.Dispose()
$g = [System.Drawing.Graphics]::FromImage($b); $g.SmoothingMode = 'AntiAlias'; $g.TextRenderingHint = 'AntiAliasGridFit'
$ink = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 28, 24, 66)); $bg = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(205, 255, 247, 234))
foreach ($l in (Get-Content $labels -Raw | ConvertFrom-Json)) {
  $f = New-Object System.Drawing.Font('Segoe UI', [float]$l.s, [System.Drawing.FontStyle]::Bold, [System.Drawing.GraphicsUnit]::Pixel); $z = $g.MeasureString($l.t, $f); $m = [int]($l.s * 0.45)
  $g.FillRectangle($bg, [float]($l.x + $m), [float]($l.y + $m), $z.Width + 4, $z.Height); $g.DrawString($l.t, $f, $ink, [float]($l.x + $m + 2), [float]($l.y + $m)) }
$g.Dispose(); $b.Save($out, [System.Drawing.Imaging.ImageFormat]::Png); $b.Dispose()
