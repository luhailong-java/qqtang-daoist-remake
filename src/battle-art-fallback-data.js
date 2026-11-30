// Authoritative default table. assets/art.json is its checked mirror; old identities are not runtime fallbacks.
export const ART_RUNTIME_FALLBACK = {
  "schemaVersion": 2,
  "runtimeBindingRevision": "classics-static-heroes-20261129",
  "characters": {
    "type": "individual-own-images",
    "assets": [
      {
        "file": "./assets/characters/classics-masters-v1/guan-yu/master-rgba.png",
        "width": 1536,
        "height": 1536,
        "rect": [
          141,
          166,
          1240,
          1229
        ],
        "sha256": "6df2f25cf206835e438250401502c2860e2bf7ebbaf830cb3ade4588cf65d6db",
        "appearanceIdentity": "guan-yu",
        "displayName": "关羽",
        "provenanceRecord": "assets/runtime/classics-character-visuals-20261129/guan-yu.json",
        "representation": "classic-static-hero-still",
        "styleUserAccepted": true,
        "visualAccepted": false,
        "nativeRuntimeVerified": false
      },
      {
        "file": "./assets/characters/classics-masters-v1/lin-chong/master-rgba.png",
        "width": 1536,
        "height": 1536,
        "rect": [
          174,
          172,
          1185,
          1223
        ],
        "sha256": "34a19b6a9fd9fdb61a888be4d9c9ed84610831658abc8427627b554791353ffd",
        "appearanceIdentity": "lin-chong",
        "displayName": "林冲",
        "provenanceRecord": "assets/runtime/classics-character-visuals-20261129/lin-chong.json",
        "representation": "classic-static-hero-still",
        "styleUserAccepted": true,
        "visualAccepted": false,
        "nativeRuntimeVerified": false
      },
      {
        "file": "./assets/characters/classics-masters-v1/sun-wukong/master-rgba.png",
        "width": 1536,
        "height": 1536,
        "rect": [
          141,
          147,
          1244,
          1214
        ],
        "sha256": "df8f2a3d36d98ade1e7c91be23520e262efbb6090519f5a98858d11b40b773cc",
        "appearanceIdentity": "sun-wukong",
        "displayName": "孙悟空",
        "provenanceRecord": "assets/runtime/classics-character-visuals-20261129/sun-wukong.json",
        "representation": "classic-static-hero-still",
        "styleUserAccepted": true,
        "visualAccepted": false,
        "nativeRuntimeVerified": false
      },
      {
        "file": "./assets/characters/classics-masters-v1/zhao-yun/master-rgba.png",
        "width": 1536,
        "height": 1536,
        "rect": [
          141,
          166,
          1232,
          1229
        ],
        "sha256": "0d44828c226510dc0377d861f39cfd4e43d382e049c29a3c4ffbc48197c3ef26",
        "appearanceIdentity": "zhao-yun",
        "displayName": "赵云",
        "provenanceRecord": "assets/runtime/classics-character-visuals-20261129/zhao-yun.json",
        "representation": "classic-static-hero-still",
        "styleUserAccepted": true,
        "visualAccepted": false,
        "nativeRuntimeVerified": false
      },
      {
        "file": "./assets/maps/exploration/creatures/30000-master-v1.png",
        "width": 1254,
        "height": 1254,
        "rect": [
          247,
          84,
          823,
          1041
        ],
        "sha256": "ac282234abf7aca126a992b1cf85157f0a9f12a83efbfc9a39768297c6e10ee4",
        "appearanceRole": "original-temporary-ordinary-draft-monster",
        "sourceEntityId": null,
        "sceneId": null,
        "generationRecord": "assets/maps/exploration/creatures/30000-master-v1.png.generation.json",
        "provenanceRecord": null,
        "visualAccepted": false,
        "artworkCatalogEntityId": 30000
      },
      {
        "file": "./assets/runtime/battle-props-20261112/bun.png",
        "width": 256,
        "height": 256,
        "rect": [
          0,
          0,
          256,
          256
        ],
        "sha256": "f95efe6fc7a7b817f2a123f0d9ebc67db00fdc46a78ec53496df8a0e467e9e83",
        "appearanceRole": "bun",
        "sourceEntityId": null,
        "sceneId": null,
        "generationRecord": "assets/runtime/battle-props-20261112/master-v1.png.generation.json",
        "provenanceRecord": "assets/runtime/battle-props-20261112/bun.png.provenance.json",
        "visualAccepted": false,
        "slot": "bun"
      },
      {
        "file": "./assets/maps/exploration/creatures/boss-extension/30006-master-v1.png",
        "width": 1254,
        "height": 1254,
        "rect": [
          57,
          138,
          1181,
          1014
        ],
        "sha256": "e725d5300428e6d814766f8fc40a9a173f65858944ee0d55570dd6f68705def8",
        "appearanceRole": "original-temporary-draft-boss",
        "sourceEntityId": null,
        "sceneId": null,
        "generationRecord": "assets/maps/exploration/creatures/boss-extension/30006-master-v1.png.generation.json",
        "provenanceRecord": null,
        "visualAccepted": false,
        "artworkCatalogEntityId": 30006
      }
    ],
    "note": "Slots0-3 use classic hero stills; existing local IDs/statistics/world display bounds remain. Old identity motion/trapped assets are ineligible. Other temporary creature/prop slots are unchanged. No native numeric RoleID bridge asserted."
  },
  "tiles": {
    "type": "individual-own-images",
    "assets": [
      null,
      null,
      null,
      {
        "file": "./assets/effects/bubbles/bomb-1/00.png",
        "width": 152,
        "height": 148,
        "rect": [
          0,
          0,
          152,
          148
        ],
        "sha256": "e87f966f273c0b9fe9a568d1c2295f72c329661e90cb576de4f2866d5d640c08",
        "appearanceRole": "static-bubble-candidate",
        "sourceEntityId": null,
        "sceneId": null,
        "generationRecord": "assets/effects/bubble-pulses-a-v1.png.generation.json",
        "provenanceRecord": "assets/effects/bubbles/bomb-1/00.png.provenance.json",
        "visualAccepted": false,
        "artworkResource": "bomb1_stand"
      },
      {
        "file": "./assets/maps/desert/pieces/1004-cloud-stone-block.png",
        "width": 176,
        "height": 212,
        "rect": [
          0,
          0,
          176,
          212
        ],
        "sha256": "d1796d9dc698d486dd0da3873b66b7afc3da7a61f63d0c0a35d8bb8707c79afa",
        "appearanceRole": "original-temporary-draft-solid-stone",
        "sourceEntityId": null,
        "sceneId": null,
        "generationRecord": "assets/maps/desert/props-a-v1.png.generation.json",
        "provenanceRecord": "assets/maps/desert/pieces/1004-cloud-stone-block.png.provenance.json",
        "visualAccepted": false,
        "assetElementId": 1004,
        "sourceElementMapping": null
      },
      {
        "file": "./assets/maps/pig/pieces/9012-wooden-crate-v3.png",
        "width": 168,
        "height": 208,
        "rect": [
          0,
          0,
          168,
          208
        ],
        "sha256": "e0b92eef5954c9900998548c5d70c8597cb5349b65ecea5986d007dbc49410e2",
        "appearanceRole": "original-temporary-draft-wooden-box",
        "sourceEntityId": null,
        "sceneId": null,
        "generationRecord": "assets/maps/pig/repair-20261028-01/repair-master.png.generation.json",
        "provenanceRecord": "assets/maps/pig/pieces/9012-wooden-crate-v3.png.provenance.json",
        "visualAccepted": false,
        "assetElementId": 9012,
        "sourceElementMapping": null
      },
      {
        "file": "./assets/maps/town/pieces/3002-pavement-light.png",
        "width": 160,
        "height": 160,
        "rect": [
          0,
          0,
          160,
          160
        ],
        "sha256": "499be0a43ef6283bfcc59bed45f570c6eab42edcaddb878f85aea4c92cfed7d6",
        "appearanceRole": "original-temporary-draft-floor",
        "sourceEntityId": null,
        "sceneId": null,
        "generationRecord": "assets/maps/town/props-b-v3.png.generation.json",
        "provenanceRecord": "assets/maps/town/pieces/3002-pavement-light.png.provenance.json",
        "visualAccepted": false,
        "assetElementId": 3002,
        "sourceElementMapping": null
      },
      {
        "file": "./assets/items/battlefield/masters/1-small-capacity.png",
        "width": 148,
        "height": 148,
        "rect": [
          0,
          0,
          148,
          148
        ],
        "sha256": "452a29a18dffb49d1ef705c7b0e409a2f0c1e6f906d4a6b307496fd82ea04b26",
        "appearanceRole": "generic-gain-compatible-fallback",
        "sourceEntityId": null,
        "sceneId": null,
        "generationRecord": "assets/items/battlefield/pickups-a-v1.png.generation.json",
        "provenanceRecord": "assets/items/battlefield/masters/1-small-capacity.png.provenance.json",
        "visualAccepted": false,
        "artworkCatalogSceneId": 1
      }
    ],
    "usedIndices": [
      3,
      4,
      5,
      6,
      7
    ],
    "unmappedIndices": [
      0,
      1,
      2
    ],
    "note": "Draft role surfaces only; sourceElementMapping stays null. Exact source-map rendering uses its separate production index. Unmapped slots do not borrow another image."
  },
  "pickups": {
    "type": "individual-own-images",
    "assets": [
      {
        "file": "./assets/items/battlefield/masters/1-small-capacity.png",
        "width": 148,
        "height": 148,
        "rect": [
          0,
          0,
          148,
          148
        ],
        "sha256": "452a29a18dffb49d1ef705c7b0e409a2f0c1e6f906d4a6b307496fd82ea04b26",
        "appearanceRole": "capacity-pickup",
        "sourceEntityId": null,
        "sceneId": 1,
        "generationRecord": "assets/items/battlefield/pickups-a-v1.png.generation.json",
        "provenanceRecord": "assets/items/battlefield/masters/1-small-capacity.png.provenance.json",
        "visualAccepted": false,
        "artworkCatalogSceneId": 1
      },
      {
        "file": "./assets/items/battlefield/masters/2-small-power.png",
        "width": 120,
        "height": 196,
        "rect": [
          0,
          0,
          120,
          196
        ],
        "sha256": "e4efc13cf9ad8684ed501307dafa99dfe666d53ec9b827d01ad775142ebb073a",
        "appearanceRole": "range-pickup",
        "sourceEntityId": null,
        "sceneId": 2,
        "generationRecord": "assets/items/battlefield/pickups-a-v1.png.generation.json",
        "provenanceRecord": "assets/items/battlefield/masters/2-small-power.png.provenance.json",
        "visualAccepted": false,
        "artworkCatalogSceneId": 2
      },
      {
        "file": "./assets/items/battlefield/masters/3-speed-boot.png",
        "width": 160,
        "height": 172,
        "rect": [
          0,
          0,
          160,
          172
        ],
        "sha256": "71eca149d597018e0b1122958763628d6fa49f5320e859de6a4569a42af291bc",
        "appearanceRole": "speed-pickup",
        "sourceEntityId": null,
        "sceneId": 3,
        "generationRecord": "assets/items/battlefield/pickups-a-v1.png.generation.json",
        "provenanceRecord": "assets/items/battlefield/masters/3-speed-boot.png.provenance.json",
        "visualAccepted": false,
        "artworkCatalogSceneId": 3
      },
      {
        "file": "./assets/runtime/battle-props-20261112/needle.png",
        "width": 256,
        "height": 256,
        "rect": [
          0,
          0,
          256,
          256
        ],
        "sha256": "b6a9df375b13ef9782793d9e5d930bd4cb3db3eede2d209b945af35f719d2d06",
        "appearanceRole": "needle",
        "sourceEntityId": null,
        "sceneId": null,
        "generationRecord": "assets/runtime/battle-props-20261112/master-v1.png.generation.json",
        "provenanceRecord": "assets/runtime/battle-props-20261112/needle.png.provenance.json",
        "visualAccepted": false,
        "slot": "needle"
      },
      {
        "file": "./assets/runtime/battle-props-20261112/shield.png",
        "width": 256,
        "height": 256,
        "rect": [
          0,
          0,
          256,
          256
        ],
        "sha256": "5a2bc511fe002764b9eb0bef64177d3661dc56d566d526ba635682c2f3ec8556",
        "appearanceRole": "shield",
        "sourceEntityId": null,
        "sceneId": null,
        "generationRecord": "assets/runtime/battle-props-20261112/master-v1.png.generation.json",
        "provenanceRecord": "assets/runtime/battle-props-20261112/shield.png.provenance.json",
        "visualAccepted": false,
        "slot": "shield"
      },
      {
        "file": "./assets/runtime/battle-props-20261112/bun.png",
        "width": 256,
        "height": 256,
        "rect": [
          0,
          0,
          256,
          256
        ],
        "sha256": "f95efe6fc7a7b817f2a123f0d9ebc67db00fdc46a78ec53496df8a0e467e9e83",
        "appearanceRole": "bun",
        "sourceEntityId": null,
        "sceneId": null,
        "generationRecord": "assets/runtime/battle-props-20261112/master-v1.png.generation.json",
        "provenanceRecord": "assets/runtime/battle-props-20261112/bun.png.provenance.json",
        "visualAccepted": false,
        "slot": "bun"
      }
    ],
    "typeIndices": {
      "capacity": 0,
      "range": 1,
      "speed": 2,
      "needle": 3,
      "shield": 4,
      "bun": 5
    },
    "note": "Explicit current gameplay-type fallbacks. Account inventory itemId is never used as sceneId. The three temporary props have unknown native IDs."
  },
  "effects": {
    "type": "individual-own-images",
    "assets": [
      {
        "file": "./assets/effects/flames/flame10/00.png",
        "width": 116,
        "height": 96,
        "rect": [
          0,
          0,
          116,
          96
        ],
        "sha256": "5bd7f8d9b45b1b612fecb4ee69b172f8a9447c1a313395afc0d94080c9fda544",
        "appearanceRole": "static-generic-danger-cell-cloud-fire",
        "artworkResource": "flame10_stand",
        "generationRecord": "assets/effects/flame-ten-burst-v1.png.generation.json",
        "provenanceRecord": "assets/effects/flames/flame10/00.png.provenance.json",
        "visualAccepted": false
      }
    ],
    "note": "Static first painted frame only; no native directional or timing claim."
  }
};
export const PICKUP_FALLBACK_SLOTS = Object.freeze({"capacity":0,"range":1,"speed":2,"needle":3,"shield":4,"bun":5});
