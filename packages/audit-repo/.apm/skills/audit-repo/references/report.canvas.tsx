import {
  Card,
  CardBody,
  CardHeader,
  Code,
  CollapsibleSection,
  Divider,
  H1,
  H2,
  Link,
  Pill,
  Row,
  Stack,
  Stat,
  Text,
  useHostTheme,
} from "cursor/canvas";

type Level = "high" | "medium" | "low";

interface Finding {
  id: string;
  phase: number;
  title: string;
  today: string;
  proposed: string;
  before: string;
  expected: string;
  after?: string;
  measured_by: string;
  win: Level;
  risk: Level;
  worse: string;
  gated: boolean;
  recommendation: string;
  evidence: { ref: string; quote: string }[];
  answer: { verdict: "agreed" | "changed" | "declined"; note: string | null } | null;
  pr?: string;
}

interface Phase {
  number: number;
  name: string;
  status: "run" | "not chosen" | "not applicable";
  summary: string;
  baseline: { label: string; value: string }[];
}

interface Report {
  repo: string;
  commit: string;
  date: string;
  phases: Phase[];
  findings: Finding[];
  dropped: { phase: number; title: string; reason: string }[];
  coverage: string[];
}

const TITLE = "__TITLE__";
const REPORT: Report = __REPORT_JSON__;

function plural(count: number, noun: string): string {
  return `${count} ${noun}${count === 1 ? "" : "s"}`;
}

function phaseName(number: number): string {
  return REPORT.phases.find((phase) => phase.number === number)?.name ?? `Phase ${number}`;
}

function PhaseRow({ phase }: { phase: Phase }) {
  const found = REPORT.findings.filter((item) => item.phase === phase.number).length;
  const ran = phase.status === "run";
  return (
    <Stack gap={4}>
      <Row gap={8} align="center" wrap>
        <Text tone={ran ? "primary" : "tertiary"}>
          {phase.number}. {phase.name}
        </Text>
        <Pill size="sm">{ran ? plural(found, "finding") : phase.status}</Pill>
      </Row>
      {phase.summary && (
        <Text size="small" tone="secondary">
          {phase.summary}
        </Text>
      )}
      {phase.baseline.length > 0 && (
        <Text size="small" tone="tertiary">
          {phase.baseline.map((entry) => `${entry.label}: ${entry.value}`).join(" · ")}
        </Text>
      )}
    </Stack>
  );
}

function FindingCard({ item }: { item: Finding }) {
  const theme = useHostTheme();
  return (
    <Card>
      <CardHeader
        trailing={
          <Row gap={6}>
            <Pill size="sm">{item.win} win</Pill>
            <Pill size="sm">{item.risk} risk</Pill>
            {item.gated && <Pill size="sm">needs approval</Pill>}
            <Pill size="sm">{item.answer ? item.answer.verdict : "to discuss"}</Pill>
          </Row>
        }
      >
        {item.id} {item.title}
      </CardHeader>
      <CardBody>
        <Stack gap={10}>
          <Text size="small" tone="tertiary">
            {phaseName(item.phase)}
          </Text>
          <Text>Today: {item.today}</Text>
          <Text>Proposed: {item.proposed}</Text>
          <div
            style={{
              background: theme.fill.quaternary,
              borderRadius: theme.radius.md,
              padding: 10,
              whiteSpace: "pre-wrap",
              fontFamily: "monospace",
              fontSize: 12,
            }}
          >
            {`Before: ${item.before}\n${item.after ? `After: ${item.after}` : `Expected: ${item.expected}`}\nMeasured by: ${item.measured_by}`}
          </div>
          <Text>Could make worse: {item.worse}</Text>
          <Text>{item.recommendation}</Text>
          {item.answer?.note && <Text>Your answer: {item.answer.note}</Text>}
          {item.pr && <Link href={item.pr}>{item.pr}</Link>}
          {item.evidence.length > 0 && (
            <CollapsibleSection title="Evidence" count={item.evidence.length}>
              <Stack gap={6}>
                {item.evidence.map((entry, index) => (
                  <Row key={`${entry.ref}-${index}`} gap={8} align="center" wrap>
                    <Code>{entry.ref}</Code>
                    <Text size="small" tone="secondary">
                      "{entry.quote}"
                    </Text>
                  </Row>
                ))}
              </Stack>
            </CollapsibleSection>
          )}
        </Stack>
      </CardBody>
    </Card>
  );
}

export default function RepoAudit() {
  const theme = useHostTheme();
  const { findings, phases, dropped, coverage } = REPORT;

  return (
    <div style={{ background: theme.bg.editor, color: theme.text.primary, padding: 24 }}>
      <Stack gap={24}>
        <Stack gap={4}>
          <H1>{TITLE}</H1>
          <Text size="small" tone="secondary">
            {REPORT.repo}, {REPORT.date}, at {REPORT.commit}
          </Text>
        </Stack>

        <Row gap={24} wrap>
          <Stat value={phases.filter((phase) => phase.status === "run").length} label="Phases run" />
          <Stat value={findings.length} label="Findings" />
          <Stat value={findings.filter((item) => item.win === "high").length} label="High wins" />
          <Stat value={findings.filter((item) => item.gated).length} label="Need approval" />
          <Stat value={dropped.length} label="Dropped on challenge" />
        </Row>

        {coverage.map((note) => (
          <Text key={note} size="small" tone="tertiary">
            {note}
          </Text>
        ))}

        <Divider />

        <Stack gap={12}>
          <H2>Phases</H2>
          {phases.map((phase) => (
            <PhaseRow key={phase.number} phase={phase} />
          ))}
        </Stack>

        <Stack gap={16}>
          <H2>Findings</H2>
          {findings.length === 0 && (
            <Text tone="secondary">No finding survived its challenge.</Text>
          )}
          {findings.map((item) => (
            <FindingCard key={item.id} item={item} />
          ))}
        </Stack>

        <CollapsibleSection title="Dropped on challenge" count={dropped.length}>
          <Stack gap={6}>
            {dropped.map((item) => (
              <Text key={`${item.phase}-${item.title}`} size="small" tone="secondary">
                {phaseName(item.phase)}: {item.title}. {item.reason}
              </Text>
            ))}
          </Stack>
        </CollapsibleSection>
      </Stack>
    </div>
  );
}
