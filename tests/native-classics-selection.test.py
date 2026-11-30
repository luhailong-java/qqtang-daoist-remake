"""Occupied native UI paths require an explicitly reviewed old/new artwork pair."""
import importlib.util
from pathlib import Path
import unittest

spec=importlib.util.spec_from_file_location('native_bundle',Path(__file__).resolve().parents[1]/'scripts/build-native-art-bundle.py')
bundle=importlib.util.module_from_spec(spec);spec.loader.exec_module(bundle)

class ClassicSelection(unittest.TestCase):
    def setUp(self):
        self.before={'file':'assets/native-client-ui/login-v1/patch/object/ui/room/char/xwk.img','sha256':'old-own','sourceSha256':'original'}
        self.after={'nativePath':'object/ui/room/char/xwk.img','file':'assets/native-client-ui/classics-character-portraits-v1/patch/object/ui/room/char/xwk.img',
                    'sha256':'new-own','sourceSha256':'original','sourceRoleId':1,'identityId':'guan-yu','supersededFile':self.before['file'],'supersededSha256':'old-own'}
        self.selection={'nativePath':self.after['nativePath'],'sourceSha256':'original','previousOwnerGroup':'ui',
                        'previousFile':self.before['file'],'previousSha256':'old-own','replacementFile':self.after['file'],
                        'replacementSha256':'new-own','sourceRoleId':1,'identityId':'guan-yu'}
    def test_exact_reviewed_pair_is_admitted(self):
        bundle.validate_classic_override(self.selection,self.before,self.after,'ui')
    def test_changed_old_art_cannot_be_silently_overwritten(self):
        self.before['sha256']='another-old-version'
        with self.assertRaises(ValueError):bundle.validate_classic_override(self.selection,self.before,self.after,'ui')
    def test_changed_new_art_requires_new_selection(self):
        self.after['sha256']='unreviewed-new-version'
        with self.assertRaises(ValueError):bundle.validate_classic_override(self.selection,self.before,self.after,'ui')
    def test_another_owner_cannot_receive_ui_override(self):
        with self.assertRaises(ValueError):bundle.validate_classic_override(self.selection,self.before,self.after,'world')
    def test_other_source_baseline_is_rejected(self):
        self.after['sourceSha256']='another-source'
        with self.assertRaises(ValueError):bundle.validate_classic_override(self.selection,self.before,self.after,'ui')
    def test_other_patch_scope_is_rejected_even_with_matching_hashes(self):
        self.after['file']='assets/native-client-world/other/patch/object/ui/room/char/xwk.img'
        self.selection['replacementFile']=self.after['file']
        with self.assertRaises(ValueError):bundle.validate_classic_override(self.selection,self.before,self.after,'ui')
    def authored_pair(self,kind):
        after=dict(self.after);selection=dict(self.selection)
        for key in ('sourceRoleId','identityId'):
            after.pop(key);selection.pop(key)
        field,value=('authoredHeroIdentity','lin-chong')if kind=='classics-promotions'else('authoredHeroIdentities',['sun-wukong','lin-chong'])
        after[field]=value;selection[field]=value;after['purpose']=selection['purpose']='Explicit authored UI illustration'
        prefix='assets/native-client-ui/'+('classics-promotions-v1'if kind=='classics-promotions'else'classics-task-portraits-v1')+'/patch/'
        after['file']=prefix+after['nativePath'];selection['replacementFile']=after['file']
        return selection,after
    def test_promotion_pair_does_not_require_invented_source_role(self):
        selection,after=self.authored_pair('classics-promotions')
        bundle.validate_authored_ui_override('classics-promotions',selection,self.before,after,'ui')
    def test_task_pair_preserves_the_explicit_multiple_hero_choice(self):
        selection,after=self.authored_pair('classics-task')
        bundle.validate_authored_ui_override('classics-task',selection,self.before,after,'ui')
    def test_changed_authored_identity_is_not_silently_selected(self):
        selection,after=self.authored_pair('classics-promotions');after['authoredHeroIdentity']='another-person'
        with self.assertRaises(ValueError):bundle.validate_authored_ui_override('classics-promotions',selection,self.before,after,'ui')
    def test_nonrole_illustrations_cannot_claim_source_role_binding(self):
        selection,after=self.authored_pair('classics-task');after['sourceRoleId']=15
        with self.assertRaises(ValueError):bundle.validate_authored_ui_override('classics-task',selection,self.before,after,'ui')

if __name__=='__main__':unittest.main()
