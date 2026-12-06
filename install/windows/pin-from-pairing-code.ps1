<#
.SYNOPSIS  Convert an 11-digit Matter manual pairing code into the 8-digit PIN that HA "Add shared device" requires.
.EXAMPLE   .\pin-from-pairing-code.ps1 -Code 12345678901
#>
param([Parameter(Mandatory)][ValidatePattern('^\d{11}$')][string]$Code)
$a = [int]$Code.Substring(1, 5)
$b = [int]$Code.Substring(6, 4)
$pin = ($b -shl 14) -bor ($a -band 0x3FFF)
'{0:D8}' -f $pin
