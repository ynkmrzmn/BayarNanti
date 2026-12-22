// Builds the results downloads (Excel and CSV) in the browser, so the server never has to store a file.
{
  const save = (blob, name) => {
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = name;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  };
  const read = id => { const el = document.getElementById(id); return el ? JSON.parse(el.textContent) : null; };
  const csvBtn = document.getElementById('download-csv');
  const xlsxBtn = document.getElementById('download-xlsx');
  if (csvBtn) csvBtn.addEventListener('click', () =>
    save(new Blob([read('result-csv')], { type: 'text/csv;charset=utf-8' }), csvBtn.dataset.filename || 'scored_customers.csv'));
  if (xlsxBtn) xlsxBtn.addEventListener('click', () => {
    // the server sends the .xlsx as base64 text; turn it back into bytes
    const bytes = Uint8Array.from(atob(read('result-xlsx')), c => c.charCodeAt(0));
    save(new Blob([bytes], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' }), xlsxBtn.dataset.filename || 'scored_customers.xlsx');
  });
}
