        // Select row by clicking anywhere on it, except on links
        document.querySelectorAll('#table-body tr').forEach(row => {
            row.addEventListener('click', function(e) {
                if (!e.target.closest('a') && !e.target.matches('input, button, svg, path')) {
                    this.classList.toggle('bg-yellow-200');
                }
            });

            // Handle click on the VM name link
            const link = row.querySelector('.vm-name-link');
            link.addEventListener('click', function(e) {
                e.stopPropagation(); // Prevent the row click event from firing
                window.location.href = this.href; // Navigate to the link's href
            });
        });

        // Search functionality
        document.getElementById('search-bar').addEventListener('input', function() {
            const searchTerm = this.value.toLowerCase();
            let visibleCount = 0;
            document.querySelectorAll('#table-body tr').forEach(row => {
                const name = row.querySelector('td:nth-child(1) a').textContent.toLowerCase();
                const vmid = row.querySelector('td:nth-child(2)').textContent.toLowerCase();
                const status = row.querySelector('td:nth-child(3)').textContent.toLowerCase();
                const memory = row.querySelector('td:nth-child(4)').textContent.toLowerCase();
                const cores = row.querySelector('td:nth-child(5)').textContent.toLowerCase();

                if (name.includes(searchTerm) || vmid.includes(searchTerm) || status.includes(searchTerm) || memory.includes(searchTerm) || cores.includes(searchTerm)) {
                    row.style.display = '';
                    visibleCount++;
                } else {
                    row.style.display = 'none';
                }
            });
            updateEntryCount(visibleCount);
        });

        // Refresh button functionality
        document.getElementById('refresh-btn').addEventListener('click', function() {
            location.reload();
        });

        // Reset filters button functionality
        document.getElementById('reset-filters-btn').addEventListener('click', function() {
            document.getElementById('search-bar').value = '';
            const event = new Event('input');
            document.getElementById('search-bar').dispatchEvent(event);

            // Reset sorting
            const rows = Array.from(document.querySelectorAll('#table-body tr'));
            const tbody = document.getElementById('table-body');
            rows.forEach(row => tbody.appendChild(row));
        });

        // Filter buttons functionality
        document.querySelectorAll('.filter-btn').forEach(button => {
            button.addEventListener('click', function() {
                const columnIndex = this.getAttribute('data-column');
                const rows = Array.from(document.querySelectorAll('#table-body tr'));

                rows.sort((a, b) => {
                    const aValue = a.querySelector(`td:nth-child(${columnIndex})`).textContent.toLowerCase();
                    const bValue = b.querySelector(`td:nth-child(${columnIndex})`).textContent.toLowerCase();
                    return aValue.localeCompare(bValue);
                });

                const tbody = document.getElementById('table-body');
                rows.forEach(row => tbody.appendChild(row));

                // Update entry count after sorting
                const visibleRows = rows.filter(row => row.style.display !== 'none');
                updateEntryCount(visibleRows.length);
            });
        });

        // Slider functionality to change VM state
        document.querySelectorAll('.vm-state-slider').forEach(slider => {
            slider.addEventListener('input', function() {
                const vmId = this.getAttribute('data-vm-id');
                const newState = ['Running', 'Paused', 'Stopped'][this.value];
                const label = this.parentElement.querySelector('span');
                label.textContent = newState;

                // Update label position based on state
                if (newState === 'Stopped') {
                    label.classList.remove('text-right', 'mr-2');
                    label.classList.add('text-left', 'ml-2');
                } else {
                    label.classList.remove('text-left', 'ml-2');
                    label.classList.add('text-right', 'mr-2');
                }

                console.log(`VM ${vmId} state changed to ${newState}`);
                // Here you would typically make an API call to update the VM state
            });
        });

        // Update entry count text
        function updateEntryCount(count) {
            const total = document.querySelectorAll('#table-body tr').length;
            document.getElementById('entry-count').textContent = `Entries 1 to ${count} of ${total}`;
        }

        // Initialize entry count
        updateEntryCount(document.querySelectorAll('#table-body tr').length);