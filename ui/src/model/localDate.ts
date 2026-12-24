/** The reader's own calendar date as `YYYY-MM-DD`. `toISOString` gives Greenwich's, which is
 *  already tomorrow on an evening in Minnesota. */
export function localIsoDate(when: Date = new Date()): string {
  const two = (n: number) => String(n).padStart(2, "0");
  return `${when.getFullYear()}-${two(when.getMonth() + 1)}-${two(when.getDate())}`;
}
