# Opens each prototype screen in the default browser with Figma capture hash params.
$promptId = "7c4e8f12-3a56-4b90-9c1d-2e8f4a6b1c03"
$screens = @(
  @{ screen = "login"; captureId = "70941f4f-721f-47be-b413-2567e4f5d184" },
  @{ screen = "disclaimer"; captureId = "0db4be30-a10b-473c-9ca0-3521504d91aa" },
  @{ screen = "dashboard"; captureId = "3fe72f22-0bd4-48c1-9c41-c310a12a1b90" },
  @{ screen = "new-assessment"; captureId = "4208889f-a228-4267-b55f-9caf4a80f9b9" },
  @{ screen = "processing"; captureId = "ab00aec1-88d7-4752-ad7d-62f44f2826a6" },
  @{ screen = "results"; captureId = "5a0daed6-672c-4158-a76a-66f643224f87" },
  @{ screen = "recovery"; captureId = "734d65e9-e153-44b8-b0db-2665016643f6" },
  @{ screen = "report"; captureId = "a0eef07a-dbe8-482c-b9a7-04544ac2aff0" },
  @{ screen = "history"; captureId = "4cb8ae74-7e67-434e-954e-8b82a0488b4c" },
  @{ screen = "errors"; captureId = "bdefa069-6b17-442a-afb8-3a2095f5cfca" }
)

foreach ($s in $screens) {
  $endpoint = [uri]::EscapeDataString("https://mcp.figma.com/mcp/capture/$($s.captureId)/submit?bindVariables=true&promptId=$promptId")
  $url = "http://127.0.0.1:8765/?export=1&screen=$($s.screen)#figmacapture=$($s.captureId)&figmaendpoint=$endpoint&figmadelay=3500&figmaselector=.screen--active"
  Write-Host "Opening $($s.screen)..."
  Start-Process $url
  Start-Sleep -Seconds 12
}