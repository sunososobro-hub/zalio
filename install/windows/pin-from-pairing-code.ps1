<#
.SYNOPSIS  把 11 位數 Matter 手動配對碼轉成 HA「新增共用裝置」需要的 8 位數 PIN。
.EXAMPLE   .\pin-from-pairing-code.ps1 -Code 12345678901
#>
param([Parameter(Mandatory)][ValidatePattern('^\d{11}$')][string]$Code)
$a = [int]$Code.Substring(1, 5)
$b = [int]$Code.Substring(6, 4)
$pin = ($b -shl 14) -bor ($a -band 0x3FFF)
'{0:D8}' -f $pin
