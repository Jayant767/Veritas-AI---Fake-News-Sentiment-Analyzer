export async function getSystemStatus() {
  const response = await fetch('/api/v1/system/status');
  if (!response.ok) throw new Error(`Backend returned ${response.status}`);
  return response.json();
}
