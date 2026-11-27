const cds = require('@sap/cds');

module.exports = cds.service.impl(async function () {
  const { CodeScans } = this.entities;

  this.on('analyzeAbap', async (req) => {
    const { fileName, code } = req.data;
    const lines = (code || '').split('\n');
    const violations = [];

    lines.forEach((line, index) => {
      if (/SELECT\s+\*/i.test(line)) {
        violations.push({
          ID: cds.utils.uuid(),
          lineNumber: index + 1,
          severity: 'Medium',
          ruleViolated: 'SELECT * Usage',
          suggestion: 'Specify explicit fields instead of SELECT * for HANA performance.'
        });
      }
      if (/UPDATE\s+mara|MODIFY\s+vbap/i.test(line)) {
        violations.push({
          ID: cds.utils.uuid(),
          lineNumber: index + 1,
          severity: 'High',
          ruleViolated: 'Direct Standard Table Write',
          suggestion: 'Use released RAP BO / EML or released SAP APIs instead of direct table writes.'
        });
      }
    });

    const scanId = cds.utils.uuid();
    const score = Math.max(0, 100 - violations.length * 25);

    const newScan = {
      ID: scanId,
      fileName,
      legacyCode: code,
      refactoredCode: '* Refactored ABAP Cloud code will appear here once AI engine is connected',
      complianceScore: score,
      status: 'Completed',
      violations
    };

    await INSERT.into(CodeScans).entries(newScan);
    return await SELECT.one.from(CodeScans).where({ ID: scanId });
  });
});