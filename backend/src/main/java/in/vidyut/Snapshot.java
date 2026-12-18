package in.vidyut;

import java.util.*;

public record Snapshot(String data_mode, int candidate_count, String model_status,
                       int unknown, List<Asset> ranking, History fleet_notes) {
    public record History(int notifications, int missing_notes, Map<String,Integer> event_counts,
                          Map<String,Integer> keyword_mentions) {}
    public Snapshot(String mode, int count, String status, int unknown, List<Asset> rows) {
        this(mode,count,status,unknown,rows,null);
    }
    public record Asset(String asset_id, int rank, Double loading_score, Double hybrid_score,
                        Double engineering_score, Double anomaly_bonus, List<String> reason_codes,
                        String evidence_status, String recommended_review) {
        boolean scored() { return hybrid_score != null; }
        void validate() {
            if (asset_id == null || !asset_id.matches("DEMO-[0-9]{4}") ||
                reason_codes == null || reason_codes.isEmpty() ||
                reason_codes.stream().anyMatch(s -> s == null || s.isBlank()))
                throw new IllegalArgumentException();
            if (!scored()) {
                if (!"unknown".equals(evidence_status) || !"data_collection".equals(recommended_review)
                    || loading_score != null || engineering_score != null || anomaly_bonus != null)
                    throw new IllegalArgumentException();
                return;
            }
            if (!"observed".equals(evidence_status) || !"engineer_triage".equals(recommended_review)
                || loading_score == null || !Double.isFinite(loading_score) || loading_score < 0
                || engineering_score == null || anomaly_bonus == null
                || !Double.isFinite(engineering_score) || !Double.isFinite(anomaly_bonus)
                || engineering_score < 0 || anomaly_bonus < 0 || !Double.isFinite(hybrid_score)
                || hybrid_score > 100 || Math.abs(engineering_score+anomaly_bonus-hybrid_score)>1e-7)
                throw new IllegalArgumentException();
        }
    }

    public Snapshot {
        if (!"synthetic".equals(data_mode) || candidate_count != 329 || ranking == null
            || ranking.size() != candidate_count || !"fitted_snapshot".equals(model_status))
            throw new IllegalArgumentException();
        var seen = new HashSet<String>();
        int missing = 0;
        double previous = 100;
        for (Asset row : ranking) {
            if (row == null) throw new IllegalArgumentException();
            row.validate();
            if (!seen.add(row.asset_id()) || row.rank() != seen.size()) throw new IllegalArgumentException();
            if (row.scored()) {
                if (missing > 0 || row.hybrid_score() > previous) throw new IllegalArgumentException();
                previous = row.hybrid_score();
            } else missing++;
        }
        if (missing != unknown) throw new IllegalArgumentException();
        ranking = List.copyOf(ranking);
    }

    public record Plan(String dataMode, int budget, int unfilled, int needsData,
                       int aboveRatingSelected, boolean tieAtBoundary, List<Asset> selected) {}

    Plan plan(int budget) {
        if (budget < 1 || budget > candidate_count) throw new IllegalArgumentException();
        int eligible = candidate_count - unknown;
        int n = Math.min(budget, eligible);
        var selected = ranking.subList(0,n);
        boolean tie = n > 0 && n < eligible &&
            ranking.get(n-1).hybrid_score().equals(ranking.get(n).hybrid_score());
        int above = (int) selected.stream().filter(a -> a.loading_score() > 1).count();
        return new Plan(data_mode,budget,budget-n,unknown,above,tie,selected);
    }
}
