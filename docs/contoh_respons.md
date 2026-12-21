# Contoh respons semua endpoint

Dihasilkan oleh `docs/buat_contoh_respons.py` (data contoh).

## POST /api/v1/pasien → 201
```
{
  "data": {
    "id": 4
  }
}
```

## GET /api/v1/pasien?per_page=2 → 200
```
{
  "data": [
    {
      "alamat": "Bandung",
      "id": 1,
      "jenis_kelamin": "P",
      "nama": "arata naoko",
      "no_hp": "081200000001",
      "no_rm": "RM-0001",
      "tgl_lahir": "1998-03-12"
    },
    {
      "alamat": "Ngawi",
      "id": 2,
      "jenis_kelamin": "L",
      "nama": "Jendral Fuad",
      "no_hp": "081200000002",
      "no_rm": "RM-0002",
      "tgl_lahir": "1985-11-02"
    }
  ],
  "meta": {
    "page": 1,
    "per_page": 2,
    "total": 4
  }
}
```

## GET /api/v1/pasien/4 → 200
```
{
  "data": {
    "alamat": null,
    "id": 4,
    "jenis_kelamin": "L",
    "nama": "Pasien Contoh",
    "no_hp": null,
    "no_rm": "CTH-89b206de",
    "tgl_lahir": "2000-01-01"
  }
}
```

## PUT /api/v1/pasien/4 → 200
```
{
  "data": {
    "id": 4
  }
}
```

## POST /api/v1/dokter → 201
```
{
  "data": {
    "id": 3
  }
}
```

## GET /api/v1/dokter → 200
```
{
  "data": [
    {
      "aktif": 1,
      "id": 1,
      "nama": "dr. wowo",
      "spesialis": "Umum"
    },
    {
      "aktif": 1,
      "id": 2,
      "nama": "dr. wiwi",
      "spesialis": "Anak"
    }
  ]
}
```

## POST /api/v1/obat → 201
```
{
  "data": {
    "id": 5
  }
}
```

## GET /api/v1/obat?per_page=2 → 200
```
{
  "data": [
    {
      "harga": 500,
      "id": 1,
      "nama": "Paracetamol 500 mg",
      "satuan": "tablet",
      "stok": 200
    },
    {
      "harga": 1500,
      "id": 2,
      "nama": "Amoxicillin 500 mg",
      "satuan": "kapsul",
      "stok": 100
    }
  ],
  "meta": {
    "page": 1,
    "per_page": 2,
    "total": 5
  }
}
```

## GET /api/v1/obat/5 → 200
```
{
  "data": {
    "harga": 500,
    "id": 5,
    "nama": "Obat Contoh",
    "satuan": "tablet",
    "stok": 5
  }
}
```

## POST /api/v1/kunjungan → 201
```
{
  "data": {
    "id": 1,
    "no_antrian": 1,
    "tgl_kunjungan": "2026-12-21"
  }
}
```

## POST /api/v1/kunjungan → 409
```
{
  "error": {
    "code": "STOK_OBAT_HABIS",
    "message": "Stok obat tidak mencukupi"
  }
}
```

## GET /api/v1/kunjungan?per_page=2 → 200
```
{
  "data": [
    {
      "id": 1,
      "id_dokter": 3,
      "id_pasien": 4,
      "no_antrian": 1,
      "status": "MENUNGGU",
      "tgl_kunjungan": "2026-12-21"
    }
  ],
  "meta": {
    "page": 1,
    "per_page": 2,
    "total": 1
  }
}
```

## GET /api/v1/kunjungan/1 → 200
```
{
  "data": {
    "diagnosa": null,
    "dokter": "dr. Contoh",
    "id": 1,
    "keluhan": "Demam",
    "no_antrian": 1,
    "pasien": "Pasien Contoh",
    "resep": [
      {
        "jumlah": 2,
        "nama": "Obat Contoh",
        "satuan": "tablet"
      }
    ],
    "status": "MENUNGGU",
    "tgl_kunjungan": "2026-12-21"
  }
}
```

## POST /api/v1/kunjungan/1/selesai → 200
```
{
  "data": {
    "id": 1,
    "status": "SELESAI"
  }
}
```

## GET /api/v1/pasien/4/riwayat → 200
```
{
  "data": [
    {
      "diagnosa": "ISPA",
      "dokter": "dr. Contoh",
      "id": 1,
      "keluhan": "Demam",
      "no_antrian": 1,
      "status": "SELESAI",
      "tgl_kunjungan": "2026-12-21"
    }
  ]
}
```

## GET /api/v1/antrian → 200
```
{
  "data": [
    {
      "dokter": "dr. Contoh",
      "id": 1,
      "id_dokter": 3,
      "keluhan": "Demam",
      "no_antrian": 1,
      "no_rm": "CTH-89b206de",
      "pasien": "Pasien Contoh",
      "status": "SELESAI"
    }
  ],
  "meta": {
    "tanggal": "2026-12-21",
    "total": 1
  }
}
```

## GET /api/v1/laporan/jumlah-kunjungan?per_page=2 → 200
```
{
  "data": [
    {
      "id": 1,
      "jumlah_kunjungan": 0,
      "nama": "arata naoko"
    },
    {
      "id": 2,
      "jumlah_kunjungan": 0,
      "nama": "Jendral Fuad"
    }
  ],
  "meta": {
    "mode": "join",
    "page": 1,
    "per_page": 2
  }
}
```

## POST /api/v1/auth/login → 200
```
{
  "data": {
    "id": 1,
    "username": "admin"
  }
}
```

## GET /api/v1/ekspor/pasien → 401
```
{
  "error": {
    "code": "BUTUH_LOGIN",
    "message": "Endpoint ini memerlukan login petugas"
  }
}
```

## GET /api/v1/ekspor/pasien?format=json → 200
```
{
  "data": [
    {
      "alamat": "Bandung",
      "jenis_kelamin": "P",
      "nama": "arata naoko",
      "no_hp": "081200000001",
      "no_rm": "RM-0001",
      "tgl_lahir": "1998-03-12"
    },
    {
      "alamat": "Ngawi",
      "jenis_kelamin": "L",
      "nama": "Jendral Fuad",
      "no_hp": "081200000002",
      "no_rm": "RM-0002",
      "tgl_lahir": "1985-11-02"
    }
  ],
  "meta": {
    "total": 4
  }
}
```

## GET /api/v1/ekspor/kunjungan?format=csv → 200
```
id,no_rm,dokter,tgl_kunjungan,no_antrian,keluhan,diagnosa,status
1,CTH-89b206de,dr. Contoh,2026-12-21,1,Demam,ISPA,SELESAI
```

## POST /api/v1/impor/pasien → 201
```
{
  "data": {
    "jumlah": 1
  }
}
```

## DELETE /api/v1/pasien/6 → 204
```
(tanpa body)
```
