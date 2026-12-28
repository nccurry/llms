# Both platforms supply the inherited IDs in ascending order.
param([int[]] $Allowed, [hashtable] $Ranks)

$keep = [Math]::Max(1, [Math]::Floor($Allowed.Count * 2 / 3))
# Never treat a CPU with missing data as the slowest one.
if ($Ranks.Count -and $Allowed.Where({ !$Ranks.ContainsKey($_) }).Count -eq 0) {
    $Allowed = $Allowed | Sort-Object -Stable { $Ranks[$_] }
}
$Allowed | Select-Object -First $keep
