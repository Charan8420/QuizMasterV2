export const formatDateTime = (isoString) => {
  if (!isoString) return null;
  // Append 'Z' to ensure the date is parsed as UTC
  const date = new Date(isoString + 'Z'); 
  return date.toLocaleString('en-US', {
    year: 'numeric', month: 'short', day: 'numeric',
    hour: '2-digit', minute: '2-digit', timeZoneName: 'short'
  });
};