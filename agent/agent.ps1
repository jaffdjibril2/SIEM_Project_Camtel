chcp 65001 > $null
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

# Fichier où on stocke la date du dernier événement traité
$fichierPosition = "$PSScriptRoot\last_position.txt"

# URL du collecteur
$urlCollecteur = "http://127.0.0.1:8000/events"

# Liste des IDs d'événements prioritaires
$idsAsurveiller = @(4624, 4625, 4634, 4647, 4672, 4688, 4720, 4722, 4725, 4726, 4732, 4728, 4740, 4776, 4778, 4779, 4719, 1102)

$intervalle = 15

Write-Host "Agent SIEM démarré. Envoi vers $urlCollecteur toutes les $intervalle secondes. Ctrl+C pour arrêter."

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

            $username = "N/A"
            $sourceIp = "N/A"
            try {
                $xml = [xml]$evt.ToXml()
                $data = $xml.Event.EventData.Data
                foreach ($item in $data) {
                    if ($item.Name -eq "TargetUserName") { $username = $item.'#text' }
                    if ($item.Name -eq "IpAddress")      { $sourceIp = $item.'#text' }
                }
            } catch {}

            $payload = @{
                server_name = $evt.MachineName
                username    = $username
                event_id    = $evt.Id
                source_ip   = $sourceIp
                details     = $evt.Message
            } | ConvertTo-Json

            try {
                $reponse = Invoke-RestMethod -Uri $urlCollecteur -Method Post -Body $payload -ContentType "application/json; charset=utf-8"
                Write-Host "Envoyé -> ID: $($evt.Id) | Utilisateur: $username | Réponse collecteur: $($reponse.message) (id=$($reponse.id))"
            } catch {
                Write-Host "ERREUR d'envoi pour l'événement ID $($evt.Id) : $($_.Exception.Message)"
            }
        }

        $plusRecent = ($evenements | Sort-Object TimeCreated -Descending | Select-Object -First 1).TimeCreated
        $plusRecent.ToString("o") | Out-File $fichierPosition -Encoding utf8
    } else {
        Write-Host "$(Get-Date -Format 'HH:mm:ss') - Aucun nouvel événement."
    }

    Start-Sleep -Seconds $intervalle
}