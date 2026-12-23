// Synthetic example: local text and array only; no network or model service.
export function invokeModel(text: string): string {
  return "Draft: " + text;
}
export function draftCampaign(brief: string): string {
  return invokeModel(brief);
}
export function publishCampaign(copy: string, queue: string[]): void {
  queue.push(copy);
}
