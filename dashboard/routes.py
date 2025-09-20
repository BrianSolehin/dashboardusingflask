from flask import Blueprint, render_template
from flask_login import login_required
import pandas as pd
from db import db 

dashboard_bp = Blueprint(
    'dashboard', 
    __name__,
    template_folder='../templates'
)

# --- ROUTE 1: DASHBOARD UTAMA (Tidak ada perubahan) ---
@dashboard_bp.route('/dashboard')
@login_required
def main_dashboard():
    engine = db.engine
    try:
        query = "SELECT * FROM laporan_kegemaran_membaca"
        df = pd.read_sql(query, engine)
    except Exception as e:
        return f"Error: {e}. Pastikan tabel 'laporan_kegemaran_membaca' sudah ada.", 500

    if df.empty:
        kpi_data = {
            'avg_score': 0, 'highest_province': {'provinsi': 'N/A', 'tingkat_kegemaran_membaca': 0},
            'lowest_province': {'provinsi': 'N/A', 'tingkat_kegemaran_membaca': 0}, 'total_provinces': 0
        }
        all_provincial_data = []
    else:
        highest_province_data = df.loc[df['tingkat_kegemaran_membaca'].idxmax()].to_dict()
        lowest_province_data = df.loc[df['tingkat_kegemaran_membaca'].idxmin()].to_dict()
        kpi_data = {
            'avg_score': round(df['tingkat_kegemaran_membaca'].mean(), 2),
            'highest_province': highest_province_data, 'lowest_province': lowest_province_data,
            'total_provinces': len(df)
        }
        all_provincial_data = df.to_dict(orient='records')

    return render_template(
        'dashboard.html', 
        kpi=kpi_data, 
        all_data=all_provincial_data
    )

# --- ROUTE 2: HALAMAN ANALISIS KOMPONEN (Versi Baru) ---
@dashboard_bp.route('/analisis/<component_name>')
@login_required
def component_analysis(component_name):
    component_map = {
        'frekuensi-membaca': {
            'column': 'frekuensi_membaca_kode', 'title': 'Frekuensi Membaca',
            'desc': 'Analisis peringkat provinsi berdasarkan seberapa sering masyarakat membaca.'
        },
        'durasi-membaca': {
            'column': 'durasi_membaca_kode', 'title': 'Durasi Membaca',
            'desc': 'Analisis peringkat provinsi berdasarkan berapa lama masyarakat membaca dalam sehari.'
        },
        'jumlah-buku': {
            'column': 'jumlah_buku_dibaca_kode', 'title': 'Jumlah Buku Dibaca',
            'desc': 'Analisis peringkat provinsi berdasarkan jumlah buku yang dibaca masyarakat.'
        }
    }

    component = component_map.get(component_name)
    if not component:
        return "Analisis tidak ditemukan", 404

    engine = db.engine
    try:
        query = f"SELECT * FROM laporan_kegemaran_membaca ORDER BY {component['column']} DESC"
        df = pd.read_sql(query, engine)
        
        summary_data = {}
        distribution_data = {}
        if not df.empty:
            col = component['column']
            summary_data['highest_province'] = df.loc[df[col].idxmax()].to_dict()
            summary_data['lowest_province'] = df.loc[df[col].idxmin()].to_dict()
            summary_data['most_common_code'] = df[col].mode()[0]

            dist_counts = df[col].value_counts().sort_index()
            distribution_data = {
                'labels': dist_counts.index.tolist(),
                'values': dist_counts.values.tolist()
            }
        
        analysis_data = df.to_dict(orient='records')
    except Exception as e:
        return f"Error membaca data: {e}", 500

    return render_template(
        'component_analysis.html',
        title=f"Analisis {component['title']}",
        description=component['desc'],
        component_title=component['title'],
        column_name=component['column'],
        data=analysis_data,
        summary=summary_data,
        distribution=distribution_data
    )