import html
import re

import streamlit as st
import mysql.connector
import pandas as pd
from database import koneksi

# =====================
# FUNGSI BANTU
# =====================

def get_connection():
    return koneksi()


def validasi_data(nim, nama, program_studi, email, cek_nim=True):
    """Mengembalikan list pesan error (kosong jika semua valid)."""
    errors = []

    if cek_nim:
        if not nim:
            errors.append("NIM wajib diisi!")
        elif not nim.isdigit():
            errors.append("NIM hanya boleh berisi angka!")

    if not nama:
        errors.append("Nama wajib diisi!")
    elif len(nama) < 3:
        errors.append("Nama minimal 3 karakter!")
    elif not re.fullmatch(r"[A-Za-z\s.',\-]+", nama):
        errors.append("Nama hanya boleh berisi huruf dan spasi!")

    if not program_studi:
        errors.append("Program Studi wajib diisi!")
    elif len(program_studi) < 3:
        errors.append("Program Studi minimal 3 karakter!")

    if not email:
        errors.append("Email wajib diisi!")
    elif not re.fullmatch(r"[\w.+\-]+@[\w\-]+(\.[\w\-]+)+", email):
        errors.append("Format email tidak valid! Contoh: nama@kampus.ac.id")

    return errors


def cek_duplikat(nim=None, email=None, kecuali_nim=None):
    """
    Mengecek NIM / email yang sudah terpakai di database.
    kecuali_nim: dipakai saat edit, agar data milik sendiri tidak dianggap duplikat.
    """
    pesan = []

    db = get_connection()
    cursor = db.cursor()

    try:
        if nim:
            cursor.execute("SELECT 1 FROM mahasiswa WHERE nim=%s", (nim,))
            if cursor.fetchone():
                pesan.append(f"NIM {nim} sudah terdaftar!")

        if email:
            if kecuali_nim:
                cursor.execute(
                    "SELECT 1 FROM mahasiswa WHERE email=%s AND nim<>%s",
                    (email, kecuali_nim)
                )
            else:
                cursor.execute(
                    "SELECT 1 FROM mahasiswa WHERE email=%s", (email,)
                )
            if cursor.fetchone():
                pesan.append(f"Email {email} sudah digunakan mahasiswa lain!")
    finally:
        cursor.close()
        db.close()

    return pesan


def tampilkan_error(daftar_pesan):
    for pesan in daftar_pesan:
        st.error(pesan)


# =====================
# MENU UTAMA
# =====================

def tampilkan_menu():

    st.sidebar.title("🎓 Aplikasi Mahasiswa")

    pilihan = st.sidebar.selectbox(
        "Pilih Menu",
        [
            "Dashboard / Beranda",
            "Tambah / Input Data",
            "Simpan Data",
            "Lihat Data",
            "Edit Data Mahasiswa",
            "Hapus Data Mahasiswa",
            "Logout"
        ]
    )

    # DASHBOARD / BERANDA
    if pilihan == "Dashboard / Beranda":

        # Mengambil data dari database
        db = get_connection()
        cursor = db.cursor()

        cursor.execute("SELECT COUNT(*) FROM mahasiswa")
        jumlah_mahasiswa = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(DISTINCT program_studi) FROM mahasiswa"
        )
        jumlah_prodi = cursor.fetchone()[0]

        cursor.close()
        db.close()

        # Escape agar username tidak bisa menyisipkan HTML/script
        username_aman = html.escape(st.session_state.get("username", ""))

        # HEADER DASHBOARD
        st.markdown("""
            <div style="
                background: linear-gradient(135deg, #142D4E, #24558A);
                padding: 30px;
                border-radius: 15px;
                color: white;
                margin-bottom: 25px;
            ">
                <h2 style="margin: 0; color: white;">
                    🎓 DASHBOARD ADMIN
                </h2>
                <p style="color: #DCE8F5; margin-bottom: 20px;">
                    Sistem Informasi Manajemen Data Mahasiswa
                </p>
                <h1 style="color: white; margin-bottom: 8px;">
                    Selamat Datang,
                </h1>
                <h2 style="color: #93C5FD; margin-top: 0;">
                    """ + username_aman + """ 👋
                </h2>
                <p style="color: #DCE8F5; margin-bottom: 0;">
                    Kelola data mahasiswa dengan mudah dan efisien.
                </p>
            </div>
        """, unsafe_allow_html=True)

        # RINGKASAN DATA
        st.subheader("📊 Ringkasan Data")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown(f"""
                <div style="
                    background: #E8F1FC;
                    padding: 22px;
                    border-radius: 12px;
                    border-left: 5px solid #3B82F6;
                ">
                    <h4 style="color: #24558A; margin: 0;">
                        👥 Total Mahasiswa
                    </h4>
                    <h1 style="color: #142D4E; margin: 8px 0;">
                        {jumlah_mahasiswa}
                    </h1>
                    <p style="color: #52677D; margin: 0;">
                        Mahasiswa terdaftar
                    </p>
                </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown(f"""
                <div style="
                    background: #E7F6EF;
                    padding: 22px;
                    border-radius: 12px;
                    border-left: 5px solid #10B981;
                ">
                    <h4 style="color: #16734B; margin: 0;">
                        📚 Program Studi
                    </h4>
                    <h1 style="color: #145A3C; margin: 8px 0;">
                        {jumlah_prodi}
                    </h1>
                    <p style="color: #52677D; margin: 0;">
                        Program studi tersedia
                    </p>
                </div>
            """, unsafe_allow_html=True)

        st.write("")

        # FITUR APLIKASI
        st.subheader("📌 Fitur Aplikasi")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("""
                <div style="
                    border: 1px solid #D5DFEA;
                    padding: 20px;
                    border-radius: 12px;
                    margin-bottom: 12px;
                ">
                    <h3 style="color: #3B82F6;">👤 Tambah Data</h3>
                    <p>Memasukkan data mahasiswa baru
                    ke dalam sistem.</p>
                </div>

                <div style="
                    border: 1px solid #D5DFEA;
                    padding: 20px;
                    border-radius: 12px;
                ">
                    <h3 style="color: #10B981;">📋 Lihat Data</h3>
                    <p>Melihat seluruh data mahasiswa
                    yang telah tersimpan.</p>
                </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown("""
                <div style="
                    border: 1px solid #D5DFEA;
                    padding: 20px;
                    border-radius: 12px;
                    margin-bottom: 12px;
                ">
                    <h3 style="color: #D97706;">💾 Simpan Data</h3>
                    <p>Menyimpan data mahasiswa
                    ke database MySQL.</p>
                </div>

                <div style="
                    border: 1px solid #D5DFEA;
                    padding: 20px;
                    border-radius: 12px;
                ">
                    <h3 style="color: #3B82F6;">✏️ Edit Data</h3>
                    <p>Memperbarui informasi
                    data mahasiswa.</p>
                </div>
            """, unsafe_allow_html=True)

        st.write("")

        st.markdown("""
            <hr>
            <div style="
                text-align: center;
                color: #8492A6;
                padding: 10px;
                font-size: 13px;
            ">
                © 2026 Aplikasi Manajemen Data Mahasiswa
            </div>
        """, unsafe_allow_html=True)

    # TAMBAH / INPUT DATA
    elif pilihan == "Tambah / Input Data":

        st.title("Form Input Data Mahasiswa")

        nim = st.text_input("NIM *")
        nama = st.text_input("Nama Mahasiswa *")
        program_studi = st.text_input("Program Studi *")

        semester = st.number_input(
            "Semester",
            min_value=1,
            max_value=14,
            step=1
        )

        email = st.text_input("Email *")

        if st.button("Lanjutkan"):

            # Bersihkan spasi di awal/akhir
            nim = nim.strip()
            nama = " ".join(nama.split())
            program_studi = " ".join(program_studi.split())
            email = email.strip().lower()

            errors = validasi_data(nim, nama, program_studi, email)

            # Cek duplikasi hanya jika format sudah benar
            if not errors:
                errors = cek_duplikat(nim=nim, email=email)

            if errors:
                tampilkan_error(errors)
                # Hapus data lama agar tidak tersimpan data yang salah
                st.session_state.pop("data_mahasiswa", None)
            else:
                st.session_state["data_mahasiswa"] = {
                    "nim": nim,
                    "nama": nama,
                    "program_studi": program_studi,
                    "semester": int(semester),
                    "email": email
                }

                st.success("Data berhasil diinput!")
                st.info("Silakan pilih menu Simpan Data.")

    # SIMPAN DATA
    elif pilihan == "Simpan Data":

        st.title("Simpan Data Mahasiswa")

        if "data_mahasiswa" in st.session_state:

            data = st.session_state["data_mahasiswa"]

            st.write("Periksa kembali data mahasiswa:")

            st.write(data)

            if st.button("Simpan Data"):

                # Cek ulang duplikasi tepat sebelum menyimpan
                # (bisa saja data sama sudah masuk sejak form diisi)
                errors = cek_duplikat(nim=data["nim"], email=data["email"])

                if errors:
                    tampilkan_error(errors)
                    st.warning(
                        "Silakan kembali ke menu Tambah / Input Data "
                        "dan perbaiki datanya."
                    )
                else:
                    db = get_connection()
                    cursor = db.cursor()

                    sql = """
                        INSERT INTO mahasiswa
                        (nim, nama, program_studi, semester, email)
                        VALUES (%s, %s, %s, %s, %s)
                    """

                    nilai = (
                        data["nim"],
                        data["nama"],
                        data["program_studi"],
                        data["semester"],
                        data["email"]
                    )

                    try:
                        cursor.execute(sql, nilai)
                        db.commit()

                        st.success("Data Mahasiswa Berhasil Disimpan!")

                        del st.session_state["data_mahasiswa"]

                    except mysql.connector.IntegrityError:
                        st.error("Data gagal disimpan: NIM atau email sudah terdaftar!")
                    except mysql.connector.Error as e:
                        st.error("Gagal menyimpan data: " + str(e))
                    finally:
                        cursor.close()
                        db.close()

        else:
            st.warning("Belum ada data yang diinput!")

    # LIHAT DATA
    elif pilihan == "Lihat Data":

        st.title("Data Mahasiswa")

        db = get_connection()

        query = "SELECT * FROM mahasiswa"

        data = pd.read_sql(query, db)

        db.close()

        if len(data) > 0:
            st.dataframe(data)
        else:
            st.info("Belum ada data mahasiswa.")

        st.write("Jumlah Mahasiswa:", len(data))

    # EDIT DATA MAHASISWA
    elif pilihan == "Edit Data Mahasiswa":

        st.title("Edit Data Mahasiswa")

        db = get_connection()

        query = "SELECT * FROM mahasiswa"
        data = pd.read_sql(query, db)

        db.close()

        if len(data) > 0:

            nim = st.selectbox(
                "Pilih NIM Mahasiswa",
                data["nim"].tolist()
            )

            mahasiswa = data[data["nim"] == nim].iloc[0]

            st.subheader("Form Edit Mahasiswa")

            nama = st.text_input(
                "Nama Mahasiswa *",
                value=mahasiswa["nama"]
            )

            program_studi = st.text_input(
                "Program Studi *",
                value=mahasiswa["program_studi"]
            )

            semester = st.number_input(
                "Semester",
                min_value=1,
                max_value=14,
                value=int(mahasiswa["semester"])
            )

            email = st.text_input(
                "Email *",
                value=mahasiswa["email"]
            )

            if st.button("Update Data"):

                nama = " ".join(nama.split())
                program_studi = " ".join(program_studi.split())
                email = email.strip().lower()

                # NIM tidak diedit, jadi tidak perlu divalidasi ulang
                errors = validasi_data(
                    nim, nama, program_studi, email, cek_nim=False
                )

                # Email tidak boleh sama dengan mahasiswa LAIN
                if not errors:
                    errors = cek_duplikat(email=email, kecuali_nim=nim)

                if errors:
                    tampilkan_error(errors)
                else:
                    db = get_connection()
                    cursor = db.cursor()

                    sql = """
                        UPDATE mahasiswa
                        SET nama=%s,
                            program_studi=%s,
                            semester=%s,
                            email=%s
                        WHERE nim=%s
                    """

                    nilai = (
                        nama,
                        program_studi,
                        int(semester),
                        email,
                        nim
                    )

                    try:
                        cursor.execute(sql, nilai)
                        db.commit()

                        st.success("Data Mahasiswa Berhasil Diperbarui!")

                        cursor.close()
                        db.close()

                        st.rerun()

                    except mysql.connector.IntegrityError:
                        st.error("Gagal memperbarui: email sudah digunakan!")
                        cursor.close()
                        db.close()
                    except mysql.connector.Error as e:
                        st.error("Gagal memperbarui data: " + str(e))
                        cursor.close()
                        db.close()

        else:
            st.warning("Belum ada data mahasiswa!")

        # HAPUS MAHASISWA
    elif pilihan == "Hapus Mahasiswa":

        st.title("Hapus Data Mahasiswa")

        db = get_connection()
        cursor = db.cursor()

        try:
            cursor.execute(
                "SELECT nim, nama, program_studi, semester, email FROM mahasiswa"
            )
            data = cursor.fetchall()

            if data:
                daftar_nim = [row[0] for row in data]

                nim = st.selectbox("Pilih NIM Mahasiswa", daftar_nim)

                cursor.execute(
                    "SELECT nim, nama, program_studi, semester, email "
                    "FROM mahasiswa WHERE nim=%s",
                    (nim,)
                )
                mhs = cursor.fetchone()

                st.subheader("Detail Mahasiswa")
                st.write("NIM:", mhs[0])
                st.write("Nama:", mhs[1])
                st.write("Program Studi:", mhs[2])
                st.write("Semester:", mhs[3])
                st.write("Email:", mhs[4])

                konfirmasi = st.checkbox(
                    "Saya yakin ingin menghapus data ini."
                )

                if st.button("Hapus Data"):
                    if konfirmasi:
                        cursor.execute(
                            "DELETE FROM mahasiswa WHERE nim=%s",
                            (nim,)
                        )
                        db.commit()
                        st.success("Data mahasiswa berhasil dihapus!")
                        st.rerun()
                    else:
                        st.warning("Centang konfirmasi terlebih dahulu.")

            else:
                st.info("Belum ada data mahasiswa.")

        except mysql.connector.Error as e:
            st.error("Terjadi kesalahan database: " + str(e))

        finally:
            cursor.close()
            db.close()

    # LOGOUT
    elif pilihan == "Logout":

        st.session_state["login"] = False
        st.session_state["username"] = ""

        st.rerun()
