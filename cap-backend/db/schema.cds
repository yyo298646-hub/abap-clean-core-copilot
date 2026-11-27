namespace sap.cleancore;
using { cuid, managed } from '@sap/cds/common';

entity CodeScans : cuid, managed {
  fileName        : String(120);
  legacyCode      : LargeString;
  refactoredCode  : LargeString;
  complianceScore : Integer;
  status          : String(20) default 'Pending';
  violations      : Composition of many Violations on violations.scan = $self;
}

entity Violations : cuid {
  scan         : Association to CodeScans;
  lineNumber   : Integer;
  severity     : String(10); // High, Medium, Low
  ruleViolated : String(100);
  suggestion   : String(500);
}