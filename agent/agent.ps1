# Fichier où on stocke la date du dernier événement traité
$fichierPosition = "$PSScriptRoot\last_position.txt"

# Liste des IDs d'événements prioritaires
$idsAsurveiller = @(4624, 4625, 4634, 4647, 4672, 4688, 4720, 4722, 4725, 4726, 4732, 4728, 4740, 4776, 4778, 4779, 4719, 1102)

# Intervalle entre chaque vérification (en secondes)
$intervalle = 15

Write-Host "Agent SIEM démarré. Vérification toutes les $intervalle secondes. Ctrl+C pour arrêter."

while ($true) {

    if (Test-Path $fichierPosition) {
        $derniereDate = (Get-Content $fichierPosition | Get-Date).AddSeconds(1)
    } else {
        $derniereDate = (Get-Date).AddHours(-1)
    }

    $filtre = @{
        LogName   = 'Security'
        Id        = $idsAsurveiller
        StartTime = $derniereDate
    }

    $evenements = Get-WinEvent -FilterHashtable $filtre -ErrorAction SilentlyContinue

    if ($evenements) {
        foreach ($evt in ($evenements | Sort-Object TimeCreated)) {
            Write-Host "ID: $($evt.Id) | Date: $($evt.TimeCreated) | Machine: $($evt.MachineName)"
        }

        $plusRecent = ($evenements | Sort-Object TimeCreated -Descending | Select-Object -First 1).TimeCreated
        $plusRecent.ToString("o") | Out-File $fichierPosition -Encoding utf8
    } else {
        Write-Host "$(Get-Date -Format 'HH:mm:ss') - Aucun nouvel événement."
    }

    Start-Sleep -Seconds $intervalle
}