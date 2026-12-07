"""Classify the eight non-VNet unresolved UI literals without running the client."""

import argparse
from hashlib import file_digest, sha256
import json
import os
from pathlib import Path
import runpy
import struct
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ARCHIVE = ROOT/'.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
PREFIX = 'QQTang-Local/runtime/client-patched/'
PIN = HERE/'route-evidence.json'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
TRANSIENT_PATH = 'res/verify.bmp'
PRODUCER_DLL_SHA = 'd55131aa1bcc60144002e257628df4bc29539eba41b0d6af9e0b110b0ec5feb5'
CONSTANTS = runpy.run_path(str(ROOT/'scripts/read-legacy-ui-constants.py'))
CLIENT = runpy.run_path(str(ROOT/'assets/native-client-characters/player-pilot-v1/classics-native-cloth-action-routing-v1/prepare.py'))
RADIO = runpy.run_path(str(HERE.parent/'spring-native-shop-vnet-tab-v1/prepare.py'))


def digest(data):
    return sha256(data).hexdigest()


def need(condition, message):
    if not condition:
        raise ValueError(message)


def nodes(raw):
    tree, _ = CONSTANTS['decode'](raw)
    return dict(RADIO['code_nodes'](tree))


def code_evidence(scope, node, begin=0, stop=None):
    code = node['bytecode'][begin:stop]
    need(code, f'Expected nonempty inert bytecode: {scope}')
    return {'scope': scope, 'startByte': begin, 'byteLength': len(code), 'sha256': digest(code)}


def ephemeral_bmp(root, indexed_names):
    """Recognize a completed runtime BMP header without reading image pixels."""
    path = root/TRANSIENT_PATH
    need(TRANSIENT_PATH not in indexed_names, 'An indexed resource shadows the transient BMP output')
    if not path.exists() and not path.is_symlink():
        return 'absent'
    need(not path.is_symlink() and path.resolve() == path and path.is_file(), 'The runtime BMP path is redirected')
    need(digest((root/'QQTModules.dll').read_bytes()) == PRODUCER_DLL_SHA, 'The runtime BMP producer differs')
    with path.open('rb') as handle:
        length = os.fstat(handle.fileno()).st_size
        header = handle.read(18)
        need(len(header) == 18, 'The runtime BMP header is incomplete')
        magic, declared, reserved1, reserved2, pixels, dib_header = struct.unpack('<2sIHHII',header)
        need(magic == b'BM' and declared == length and reserved1 == reserved2 == 0
             and 12 <= dib_header <= 124 and 14+dib_header <= pixels < length
             and os.fstat(handle.fileno()).st_size == length, 'The runtime BMP header or length is not stable')
    return 'present-transient-bmp-header-verified'


def summary(pack):
    modules = {name: nodes(pack.read(PREFIX+f'res/uiRes/{name}.pyc'))
               for name in ('uiRoom','uiSelRoom','uiMain','uiLogin','uiShop')}
    room, lobby, main, login = (modules[key] for key in ('uiRoom','uiSelRoom','uiMain','uiLogin'))
    face_init, face_setter = '?.UI_children_room.OnInit', '?.setRoomFacePage'
    face_popup = '?.UI_children_room.children.chatArea.children.faceBtn.children.faceDlg'
    need(RADIO['literals'](room[face_popup])['visible'] == 0, 'The face popup initial visibility changed')
    code = dict(RADIO['instructions'](room[face_init]))
    need(code[256] == code[273] == (116,b'setRoomFacePage') and code[259] == code[276] == (100,0)
         and code[265] == code[282] == (131,2), 'Both room face modes must prepare page zero')
    code = dict(RADIO['instructions'](room[face_setter]))
    need((code[114],code[120],code[130],code[134],code[143])
         == ((116,b'Win_SetImg'),(100,b'res/uires/face/faces/member/%03d.img'),(131,2),
             (116,b'Win_ShowWidget'),(131,2))
         and (code[256],code[262],code[272],code[276],code[285])
         == ((116,b'Win_SetImg'),(100,b'res/uires/face/faces/%03d.img'),(131,2),
             (116,b'Win_ShowWidget'),(131,2)), 'Face page formatting no longer assigns the image before visibility')

    mid = '?.UI_children_selRoom.children.tipGuide'
    need(RADIO['literals'](lobby[mid])['rect'] == [430,496,1,1]
         and lobby[mid+'.OnTimer']['names'] == (b'Win_SetValue',b'this',b'Win_Timer'),
         'The lobby guide placeholder geometry or timer changed')
    timer = '?.UI_children_selRoom.children.room1.children.time'
    need(RADIO['literals'](lobby[timer])['visible'] == 0
         and b'.time' not in lobby['?.updateRoom']['consts'],
         'Room cards reference their timer as an active control')

    tips = '?.TTipDown'
    need(RADIO['literals'](main[tips])['enable'] == 0, 'The help tip prototype is enabled')
    tip_users = [(scope, op) for scope,node in main.items() for _,(op,value) in RADIO['instructions'](node)
                 if value == b'TTipDown' and op in (90,97,101,116)]
    need(tip_users == [('?',90)], 'The main script now references the help tip class outside its declaration')

    wedding = '?.UI.children.marriageConfirmDlg'
    variants = ['object/ui/marriage/dlg_marriageConfirmWest.img','object/ui/marriage/dlg_marriageConfirmChina.img']
    code = dict(RADIO['instructions'](main['?.SetWeddingRoom']))
    need(RADIO['literals'](main[wedding])['visible'] == 0 and all(path.encode() in main['?']['consts'] for path in variants)
         and (code[297], code[300], code[303], code[306])
         == ((116,b'Win_SetImg'),(116,b'uiMarriageConfirmDlg'),(124,5),(131,2)),
         'The wedding dialog no longer has both mode-assigned artwork variants')

    verification = '?.ShowVerifyDlg'
    code = dict(RADIO['instructions'](login[verification]))
    need(b'res/verify.bmp' in login[verification]['consts']
         and (116,b'Win_SetImg') in code.values(), 'The login verification image consumer changed')
    dll = pack.read(PREFIX+'QQTModules.dll')
    need(digest(dll) == PRODUCER_DLL_SHA, 'The verification-image producer DLL changed')
    view = CLIENT['pe_reader'](dll)
    need(view(0x10079EA8,15) == b'res/verify.bmp\0' and view(0x10079E94,16) == b'ShowVerifyDlg()\0'
         and view(0x1007A2F8,3) == b'wb\0', 'The verification dialog no longer uses the transient local BMP')
    for image_call, dialog_call in ((0x1000BF40,0x1000BF72), (0x1000C6A7,0x1000C6D9)):
        need(view(image_call,5) == struct.pack('<BI',0x68,0x10079EA8)
             and view(image_call+14,5) == struct.pack('<Bi',0xE8,0x10016DE0-image_call-19)
             and view(dialog_call,5) == struct.pack('<BI',0x68,0x10079E94),
             'The verification image producer-to-dialog route changed')
    need(view(0x10016DE6,5) == struct.pack('<BI',0x68,0x1007A2F8)
         and view(0x10023203,7) == bytes.fromhex('66c7442410424d'),
         'Verification output is no longer opened for writing or tagged as a BMP')

    return {
        'object/ui/marriage/dlg_marriageconfirm.img': {
            'classification': 'hidden default with actual mode-specific artwork',
            'substitutes': variants, 'scopeEvidence': code_evidence('?.SetWeddingRoom',main['?.SetWeddingRoom'],297,310),
            'crossModeRuntimeOrderVerified': False},
        'object/ui/selroom/tip_guidemid.img': {
            'classification': 'initial 1x1 guide placeholder',
            'widgetRectPx': [430,496,1,1], 'substitutesInFixedIndex': [
                'object/ui/selRoom/tip_GuideMidRight.img','object/ui/selRoom/tip_GuideMidUnder.img',
                'object/ui/selRoom/tip_GuideMidUpper.img'],
            'timerEvidence': code_evidence(mid+'.OnTimer',lobby[mid+'.OnTimer']),
            'lastMileVariantSelectionVerified': False},
        'res/uires/face/faces/00.img': {
            'classification': 'hidden popup template image overwritten before each dynamic face is exposed',
            'effectivePatterns': ['res/uiRes/face/faces/%03d.img','res/uiRes/face/faces/member/%03d.img'],
            'initialPageCall': code_evidence(face_init,room[face_init],249,286),
            'pageSetter': code_evidence(face_setter,room[face_setter]),
            'livePopupWasOpened': False},
        **{path: {'classification': 'disabled help tooltip prototype; no direct class load in uiMain',
                  'scopeEvidence': code_evidence(scope,main[scope]), 'nativeRuntimeRouteObserved': False}
           for path,scope in (
               ('res/uires/help/arrow_up_left.img',tips+'.children.point'),
               ('res/uires/help/help_small.img',tips),
               ('res/uires/help/help_tittle.img',tips+'.children.title'))},
        'res/uires/selroom/fangjian_time.img': {
            'classification': 'room card time graphic has a hidden template and no direct assignment in updateRoom',
            'scopeEvidence': code_evidence(timer,lobby[timer]),
            'refreshEvidence': code_evidence('?.updateRoom',lobby['?.updateRoom']),
            'nativeRuntimeRouteObserved': False},
        TRANSIENT_PATH: {
            'classification': 'runtime verification data written before ShowVerifyDlg, outside authored art',
            'producerNativePath': 'QQTModules.dll','producerDllSha256': PRODUCER_DLL_SHA,
            'binaryWriteMode': 'wb', 'formatMarker': 'BM', 'formatMarkerWrite': '0x10023203',
            'producerCallSites': ['0x1000bf40','0x1000c6a7'], 'notificationSites': ['0x1000bf72','0x1000c6d9'],
            'consumerEvidence': code_evidence(verification,login[verification]),
            'verificationImageReadOrRetained': False},
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    with ARCHIVE.open('rb') as archive:
        need(file_digest(archive,'sha256').hexdigest() == ARCHIVE_SHA, 'The fixed reference archive changed')
    with ZipFile(ARCHIVE) as source:
        audit = summary(source)
    receipt = {'schemaVersion': 1,'originalQualifiedLiteralCount': len(audit),'sourceArchiveSha256': ARCHIVE_SHA,
               'scope': 'Inert bytecode and fixed native code routes; no client execution.',
               'nativeRuntimeVerified': False,'literals': audit}
    data = (json.dumps(receipt,ensure_ascii=False,indent=2)+'\n').encode()
    if args.check:
        need(PIN.read_bytes() == data,'Frozen literal route evidence differs')
    else:
        PIN.write_bytes(data)
    print(f'Verified {len(audit)} original qualified UI literal routes and their static limits.')


if __name__ == '__main__':
    main()
