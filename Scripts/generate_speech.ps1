$outputPath = "C:\Users\tnduk\Business-OS\Businesses\Digital-Products-Business\Production\output\kie_narrator_audio.wav"
$text = "The physiological sigh is the fastest way to reset your nervous system. Take a double inhale through your nose, then a long slow exhale through your mouth. Do this three times and feel the difference instantly. This technique is backed by Stanford neuroscience research."

Add-Type -AssemblyName System.Speech
$speak = New-Object System.Speech.Synthesis.SpeechSynthesizer
$speak.SetOutputToWaveFile($outputPath)
$speak.Speak($text)
$speak.Dispose()

if (Test-Path $outputPath) {
    $size = (Get-Item $outputPath).Length
    Write-Output "Audio generated: $outputPath ($([math]::Round($size/1024)) KB)"
} else {
    Write-Error "Failed to generate audio"
    exit 1
}
