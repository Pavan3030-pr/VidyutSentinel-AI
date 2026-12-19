from datetime import date,timedelta
from unittest import TestCase
from app.replay import replay, selection_policy


class ReplayTests(TestCase):
    def test_frozen_cohort_and_boundaries(self):
        end=date(2026,5,31)
        split=end-timedelta(days=30)
        events={f'u{i:02}':{split:1} for i in range(21)}
        events['u20'][end]=1
        events['u00'][end+timedelta(days=1)]=1
        events['new']={end:1}
        def check(ids,history,loads,cut):
            self.assertEqual(cut,split)
            self.assertEqual(len(ids),21)
            self.assertNotIn('new',ids)
            self.assertFalse(loads)
            self.assertTrue(all(max(v)==split for v in history.values()))
            return [dict(asset_id=k,engineering_score=1) for k in sorted(ids,reverse=True)],'test'
        folds=replay(events,end,check)
        self.assertEqual(len(folds),3)
        self.assertTrue(all(f['skip_reason']=='Insufficient historical cohort' for f in folds[:2]))
        f=folds[2]
        self.assertEqual(f['winner'],'hybrid')
        self.assertIn('frequency_blend',f['benchmark'])
        self.assertEqual(len(f['benchmark']['frequency_blend']),4)
        self.assertEqual((f['active'],f['recent'],f['weighted'],f['hybrid']),(1,0,0,1))

    def test_no_eligible_window(self):
        folds=replay({},date(2026,5,31),None)
        self.assertEqual(len(folds),3)
        self.assertTrue(all(f['skip_reason'] and not f['benchmark'] for f in folds))

    def test_exploratory_winner_not_promoted(self):
        folds=[dict(active=6,benchmark={"frequency":[{}, {}, {"ndcg":.302}],"hybrid":[{}, {}, {"ndcg":.179}]})]
        policy=selection_policy(folds)
        self.assertEqual(policy["exploratory_leader"],"frequency")
        self.assertEqual(policy["production"],"hybrid")
        self.assertEqual(policy["status"],"independent_validation_required")
        self.assertIsNone(selection_policy([])["exploratory_leader"])
