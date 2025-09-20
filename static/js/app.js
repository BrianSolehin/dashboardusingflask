document.addEventListener('DOMContentLoaded', function() {
    
    if (typeof provincialData !== 'undefined' && provincialData.length > 0) {
        
        const sortedData = [...provincialData].sort((a, b) => b.tingkat_kegemaran_membaca - a.tingkat_kegemaran_membaca);

        // --- Bagian 1: Logika untuk TAB PERINGKAT (langsung jalan karena tab-nya aktif) ---
        const rankingChartCanvas = document.getElementById('rankingChart');
        if (rankingChartCanvas) {
            new Chart(rankingChartCanvas.getContext('2d'), {
                type: 'bar',
                data: {
                    labels: sortedData.map(p => p.provinsi),
                    datasets: [{
                        label: 'Tingkat Kegemaran Membaca',
                        data: sortedData.map(p => p.tingkat_kegemaran_membaca),
                        backgroundColor: 'rgba(54, 162, 235, 0.6)',
                        borderColor: 'rgba(54, 162, 235, 1)',
                        borderWidth: 1
                    }]
                },
                options: {
                    indexAxis: 'y', responsive: true, maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: { x: { beginAtZero: true, title: { display: true, text: 'Skor TGM' } } }
                }
            });
        }
        
        // --- Bagian 2: Logika untuk TAB PROFIL (jalan saat tab diklik) ---
        const provinceSelect = document.getElementById('provinceSelect');
        const provinceDetailsDiv = document.getElementById('provinceDetails');
        const profileChartCanvas = document.getElementById('profileChart');
        const profileTab = document.querySelector('#profile-tab'); // Ambil tombol tab profil
        let profileChart = null;

        if (profileTab) {
            // Event ini hanya akan berjalan SEKALI saat tab diklik pertama kali
            $(profileTab).one('shown.bs.tab', function() {
                console.log("Tab Profil ditampilkan, menginisialisasi komponen...");

                // Isi dropdown dengan nama provinsi
                sortedData.forEach(p => {
                    const option = document.createElement('option');
                    option.value = p.provinsi;
                    option.textContent = p.provinsi;
                    provinceSelect.appendChild(option);
                });

                // Tampilkan data pertama kali untuk provinsi teratas SETELAH TAB AKTIF
                if (sortedData.length > 0) {
                    updateProfileView(sortedData[0].provinsi);
                }
            });

            // Event listener ini akan berjalan SETIAP KALI dropdown diganti
             provinceSelect.addEventListener('change', (event) => {
                updateProfileView(event.target.value);
            });
        }

        function updateProfileView(provinceName) {
            const data = provincialData.find(p => p.provinsi === provinceName);
            if (!data) return;

            provinceDetailsDiv.innerHTML = `<p class="mb-1"><strong>Skor TGM:</strong> ${data.tingkat_kegemaran_membaca}</p><p><strong>Peringkat:</strong> #${sortedData.findIndex(p => p.provinsi === provinceName) + 1} dari ${sortedData.length}</p>`;

            const chartData = {
                labels: ['Frekuensi Membaca', 'Durasi Membaca', 'Jumlah Buku', 'Frekuensi Internet', 'Durasi Internet'],
                datasets: [{
                    label: 'Skor Komponen',
                    data: [
                        data.frekuensi_membaca_kode, data.durasi_membaca_kode, data.jumlah_buku_dibaca_kode,
                        data.frekuensi_akses_internet_kode, data.durasi_akses_internet_kode
                    ],
                    fill: true, backgroundColor: 'rgba(54, 162, 235, 0.2)', borderColor: 'rgb(54, 162, 235)',
                    pointBackgroundColor: 'rgb(54, 162, 235)',
                }]
            };

            if (profileChart) {
                profileChart.data = chartData;
                profileChart.update();
            } else {
                // Buat grafik baru HANYA jika belum ada
                profileChart = new Chart(profileChartCanvas.getContext('2d'), {
                    type: 'bar',
                    data: chartData,
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: { legend: { display: true } },
                        scales: {
                            x: { title: { display: true, text: 'Komponen' } },
                            y: { beginAtZero: true, suggestedMax: 5, title: { display: true, text: 'Skor (kode)' } }
                        }
                    }
                });

            }
        }

        // --- Bagian 3: Logika untuk TAB DATA MENTAH (jalan saat tab diklik) ---
        const dataTab = document.querySelector('#data-tab');
        if (dataTab) {
            $(dataTab).one('shown.bs.tab', function() {
                console.log("Tab Data Mentah ditampilkan, menginisialisasi DataTable...");
                $('#dataTable').DataTable();
            });
        }

    } else {
        console.warn("Tidak ada data 'provincialData' untuk ditampilkan.");
    }
});