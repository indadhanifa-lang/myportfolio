    // Spotlight: eases toward the cursor, one transform update per frame
    const spotlight = document.getElementById('spotlight');
    let spotX = innerWidth / 2, spotY = innerHeight / 2, mouseX = spotX, mouseY = spotY, spotFrame = 0;
    const moveSpotlight = () => {
      spotX += (mouseX - spotX) * 0.15;
      spotY += (mouseY - spotY) * 0.15;
      spotlight.style.transform = `translate3d(${spotX}px, ${spotY}px, 0)`;
      spotFrame = Math.abs(mouseX - spotX) + Math.abs(mouseY - spotY) > 0.5 ? requestAnimationFrame(moveSpotlight) : 0;
    };
    document.addEventListener('mousemove', (e) => {
      mouseX = e.clientX; mouseY = e.clientY;
      if (!spotFrame) spotFrame = requestAnimationFrame(moveSpotlight);
    }, { passive: true });

    // Scroll Reveal
    const revealElements = document.querySelectorAll('.reveal, .reveal-card');
    const revealObserver = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) entry.target.classList.add('active');
      });
    }, { threshold: 0.1, rootMargin: '0px 0px -50px 0px' });
    revealElements.forEach(el => revealObserver.observe(el));

    // Skill Bars
    const skillFills = document.querySelectorAll('.skill-fill');
    const skillObserver = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.style.width = entry.target.dataset.width;
          entry.target.classList.add('active');
        }
      });
    }, { threshold: 0.5 });
    skillFills.forEach(el => skillObserver.observe(el));

    // Active Nav
    const sections = document.querySelectorAll('section[id]');
    const navLinks = document.querySelectorAll('.nav-link');
    let navFrame = 0;
    window.addEventListener('scroll', () => {
      if (navFrame) return; // at most one check per frame
      navFrame = requestAnimationFrame(() => {
        navFrame = 0;
        let current = '';
        sections.forEach(section => {
          if (scrollY >= section.offsetTop - 200) current = section.getAttribute('id');
        });
        navLinks.forEach(link => link.classList.toggle('active', link.getAttribute('href') === '#' + current));
      });
    }, { passive: true });

    // Mobile Menu
    const menuBtn = document.getElementById('menuBtn');
    const closeMenuBtn = document.getElementById('closeMenuBtn');
    const mobileMenu = document.getElementById('mobileMenu');
    menuBtn.addEventListener('click', () => mobileMenu.classList.add('open'));
    closeMenuBtn.addEventListener('click', () => mobileMenu.classList.remove('open'));
    document.querySelectorAll('.mobile-nav-link').forEach(link => {
      link.addEventListener('click', () => mobileMenu.classList.remove('open'));
    });

    // In-page links scroll without adding #section to the address bar
    const clearHash = () => { if (location.hash) history.replaceState(null, '', location.pathname + location.search); };
    // An opened link like /#contact: scroll there ourselves, then tidy the address bar
    window.addEventListener('load', () => {
      const target = location.hash.length > 1 && document.getElementById(location.hash.slice(1));
      if (target) target.scrollIntoView();
      clearHash();
    });
    document.addEventListener('click', e => {
      const link = e.target.closest('a[href^="#"]');
      const target = link && link.getAttribute('href').length > 1 && document.querySelector(link.getAttribute('href'));
      if (!target) return;
      e.preventDefault();
      target.scrollIntoView();
      clearHash();
    });

    // Toast
    function showToast(msg, isError = false) {
      const toast = document.getElementById('toast');
      toast.querySelector('span').textContent = msg;
      toast.classList.toggle('error', isError);
      toast.querySelector('iconify-icon').setAttribute('icon', isError ? 'lucide:circle-alert' : 'lucide:check-circle');
      toast.classList.add('show');
      clearTimeout(showToast.timer);
      showToast.timer = setTimeout(() => toast.classList.remove('show'), 3000);
    }

    // Contact form: sends through Web3Forms, which emails the message to the inbox tied to the access key
    document.getElementById('contactForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const form = e.target;
      const btn = form.querySelector('button[type="submit"]');
      const label = btn.querySelector('span');
      btn.disabled = true;
      label.textContent = 'Sending...';
      try {
        const res = await fetch('https://api.web3forms.com/submit', { method: 'POST', body: new FormData(form) });
        const data = await res.json();
        if (!data.success) throw new Error(data.message);
        form.reset();
        showToast('Message sent. I will get back to you soon.');
      } catch {
        showToast('Message not sent. Check your connection and try again.', true);
      } finally {
        btn.disabled = false;
        label.textContent = 'Send message';
      }
    });

    // Copy email / phone
    document.querySelectorAll('.contact-copy').forEach(btn => {
      btn.addEventListener('click', () => {
        navigator.clipboard.writeText(btn.dataset.copy).then(
          () => showToast(`Copied ${btn.dataset.copy}`),
          () => showToast('Copy failed. Select the text instead.')
        );
      });
    });

    // ==================== LIGHTBOX ====================
    // Data for the project lightbox: screenshots on the left, details on the right
    const projects = [
      {
        title: "Kindergarten E-Learning System",
        subtitle: "An Interactive E-Learning and Developmental Checklist System for Kindergarten Learners at SPC — BSIT Capstone",
        tags: [["E-Learning", "tag-indigo"], ["Capstone", "tag-cyan"], ["4th Year", "tag-purple"]],
        description: "A local web system for SPC's kindergarten. Kids play learning activities, and their scores fill the DepEd ECCD Developmental Checklist automatically, so teachers no longer check worksheets and record scores by hand. It runs on the school's network with a teacher supervising, adding to classroom teaching rather than replacing it.",
        features: [
          ["lucide:gamepad-2", "Learners pick an avatar, play assigned games and earn stars and badges"],
          ["lucide:clipboard-check", "Reading, Writing and Math games score the ECCD checklist automatically"],
          ["lucide:eye", "Teacher-rated Health, Gross Motor and Arts and Crafts modules"],
          ["lucide:users", "Learner management, module assignment and weekly lessons"],
          ["lucide:monitor-play", "Live class sessions with a classroom record of scores"],
          ["lucide:printer", "Report Center: class list, progress reports, Ready for Grade 1 and promotion history"]
        ],
        tech: ["React", "Next.js", "PostgreSQL"],
        credits: ["Stephen Adolf V. Plaza", "Hanifa A. Indad"],
        images: [
          { src: "assets/images/kindergarten-hifi/1.png", label: "Login — User authentication" },
          { src: "assets/images/kindergarten-hifi/2.png", label: "Teacher — Dashboard" },
          { src: "assets/images/kindergarten-hifi/3.png", label: "Teacher — Learners and class list" },
          { src: "assets/images/kindergarten-hifi/4.png", label: "Learner — Choose your profile" },
          { src: "assets/images/kindergarten-hifi/5.png", label: "Learner — Ready to start" },
          { src: "assets/images/kindergarten-hifi/6.png", label: "Learner — Writing activity" },
          { src: "assets/images/kindergarten-hifi/7.png", label: "Learner — Class ended with score" }
        ]
      },
      {
        title: "CDO Travel and Tours",
        subtitle: "Tour booking system — 3rd Year Project",
        tags: [["Travel Site", "tag-cyan"], ["3rd Year", "tag-purple"]],
        description: "A tour booking system for trips around Cagayan de Oro, with a customer site for browsing and booking tours, plus admin and staff dashboards for bookings, payments, itineraries and reports.",
        features: [
          ["lucide:map", "Landing page with tour listings and popular picks"],
          ["lucide:calendar-check", "Online tour booking for customers"],
          ["lucide:layout-dashboard", "Admin and staff dashboards for bookings and payments"],
          ["lucide:route", "Tour and itinerary management"],
          ["lucide:bar-chart-3", "Booking transactions and reports"]
        ],
        tech: ["PHP", "Laravel", "MySQL", "Blade", "JS"],
        images: [
          { src: "assets/images/CDO-Travel-and-Tours-Hifi/homepage-viewport.png", label: "Homepage — Hero and popular picks" },
          { src: "assets/images/CDO-Travel-and-Tours-Hifi/homepage-full.png", label: "Homepage — Full page with tour listings" },
          { src: "assets/images/CDO-Travel-and-Tours-Hifi/admin-dashboard.png", label: "Admin — Dashboard overview" },
          { src: "assets/images/CDO-Travel-and-Tours-Hifi/staff-dashboard.png", label: "Staff — Dashboard overview" }
        ]
      },
      {
        title: "BISDAK VAPESHOP",
        subtitle: "Online vape shop — 3rd Year Project",
        tags: [["E-Commerce", "tag-emerald"], ["3rd Year", "tag-purple"]],
        description: "An IoT vape shop system that uses an Arduino barcode scanner and stock weight detector, with an online storefront for reservations and admin and staff panels for point of sale, inventory and sales reports.",
        features: [
          ["lucide:store", "Storefront with devices, e-liquids and disposables"],
          ["lucide:calendar-check", "Cart and product reservations for customers"],
          ["lucide:receipt", "Point of sale and transaction history for staff"],
          ["lucide:scan-barcode", "Barcode scanner for fast product checkout"],
          ["lucide:package", "Inventory tracking with load cell sensors"],
          ["lucide:bar-chart-3", "Sales and inventory reports for admins"]
        ],
        tech: ["PHP", "CodeIgniter", "MySQL", "Bootstrap", "Arduino"],
        credits: ["Stephen Adolf V. Plaza", "Hanifa A. Indad"],
        images: [
          { src: "assets/images/bisdak-hifi/image19.jpeg", label: "Storefront — Home page" },
          { src: "assets/images/bisdak-hifi/image20.jpeg", label: "Storefront — Vape devices" },
          { src: "assets/images/bisdak-hifi/image21.jpeg", label: "Storefront — E-liquids" },
          { src: "assets/images/bisdak-hifi/image22.jpeg", label: "Storefront — Disposable vapes" },
          { src: "assets/images/bisdak-hifi/image1.jpeg", label: "Admin — Dashboard" },
          { src: "assets/images/bisdak-hifi/image2.jpeg", label: "Admin — Staff management" },
          { src: "assets/images/bisdak-hifi/image3.jpeg", label: "Admin — Customer management" },
          { src: "assets/images/bisdak-hifi/image4.jpeg", label: "Admin — Categories" },
          { src: "assets/images/bisdak-hifi/image5.jpeg", label: "Admin — Products" },
          { src: "assets/images/bisdak-hifi/image6.jpeg", label: "Admin — Add product" },
          { src: "assets/images/bisdak-hifi/image7.jpeg", label: "Admin — Load cell sensors" },
          { src: "assets/images/bisdak-hifi/image11.jpeg", label: "Admin — Inventory report" },
          { src: "assets/images/bisdak-hifi/image16.jpeg", label: "Staff — Inventory" },
        ]
      },
      {
        title: "Movies & Poster",
        subtitle: "Multimedia subject — 3rd Year",
        tags: [["Multimedia", "tag-amber"], ["3rd Year", "tag-purple"]],
        tech: ["Video Production", "Editing", "Storytelling"],
        images: [
          { src: "assets/images/SIMBAHAN%20POSTER.jpg", label: "Simbahan — Movie Poster", trailer: 0 },
          { src: "assets/images/almost-you-poster.jpg", label: "Almost You — Movie Poster", trailer: 1 }
        ],
        trailers: [
          { name: "Simbahan", src: "assets/videos/SIMBAHAN%20TRAILER.mp4", movie: "assets/videos/simbahan-movie.mp4", poster: "assets/images/SIMBAHAN%20POSTER.jpg",
            about: "A short horror film." },
          { name: "Almost You", src: "assets/videos/almost-you-trailer.mp4", movie: "assets/videos/almost-you-movie.mp4", poster: "assets/images/almost-you-poster.jpg",
            about: "A complete short film from planning to final export. Includes filming, editing, audio mixing, and visual storytelling across the full runtime. Directed by Kesey G. Decierdo. Starring Metch, Mc Ameril, Jun Alexes, Xyron, Hanifa, Vincent Art, Sam Daniel, Stephen, Kenn Mark, and Derek John." }
        ]
      },
      {
        title: "SnackBuddy",
        subtitle: "Food/snack ordering website — 2nd Year Project",
        tags: [["Web Design", "tag-indigo"], ["2nd Year", "tag-purple"]],
        description: "A food/snack ordering website designed for our web development subject. Features product listings and a clean ordering interface.",
        features: [
          ["lucide:layout-template", "Landing page with a hero section and snack collage"],
          ["lucide:cookie", "Snack recipes sorted into Sweet, Salty and No Cook"],
          ["lucide:upload", "Upload your own snacks to each category"],
          ["lucide:list-checks", "Task Activity page that groups uploaded snacks"]
        ],
        tech: ["HTML", "CSS", "PHP"],
        images: [
          { src: "assets/images/snackbuddy/IMG_20250827_131627.jpg", label: "Home — Landing page with hero section and snack collage" },
          { src: "assets/images/snackbuddy/IMG_20250827_131734.jpg", label: "Snack Recipes Activity — Sweet snacks with upload feature" },
          { src: "assets/images/snackbuddy/IMG_20250827_131754.jpg", label: "Snack Recipes Activity — Salty & No Cook snack categories" },
          { src: "assets/images/snackbuddy/IMG_20250827_131708.jpg", label: "Task Activity — Uploaded snacks organized by category" }
        ]
      },
      {
        title: "Dragon Sliter",
        subtitle: "Game development project — 2nd Year",
        tags: [["Game Dev", "tag-rose"], ["2nd Year", "tag-purple"]],
        description: "A dragon snake game built as a team for our programming subject. Choose your dragon, pick a theme, and survive as long as you can!",
        features: [
          ["lucide:flame", "3 dragons: Red, Blue and Green"],
          ["lucide:mountain", "3 worlds: Forest, Ice and Lava"],
          ["lucide:gauge", "4 difficulty levels, power-ups and a leaderboard"],
          ["lucide:keyboard", "Arrow keys to move · Esc to pause · M for music"]
        ],
        credits: ["Hanifa Indad", "Zues Sabit"],
        tech: ["Python", "Pygame"],
        play: true,
        images: [
          { src: "assets/images/dragon-sliter/menu.jpg", label: "Dragon Sliter — Main menu" },
          { src: "assets/images/dragon-sliter/theme-select.jpg", label: "Dragon Sliter — Select a theme (Lava, Forest, Ice)" },
          { src: "assets/images/dragon-sliter/dragon-select.jpg", label: "Dragon Sliter — Select a dragon (Red, Blue, Green)" },
          { src: "assets/images/dragon-sliter/gameplay.jpg", label: "Dragon Sliter — Gameplay (Forest theme)" }
        ]
      },
      {
        title: "Building an IT Career in the Age of AI",
        group: "certificates",
        subtitle: "Certificate of Attendance presented to Hanifa A. Indad",
        tags: [["Attendance", "tag-emerald"]],
        cert: {
          citation: "For active participation in the IT Assembly Seminar entitled \"Building an IT Career in the Age of Artificial Intelligence\".",
          facts: [
            ["lucide:mic", "Event", "IT Assembly Seminar"],
            ["lucide:calendar", "Date", "August 20, 2026"],
            ["lucide:map-pin", "Venue", "Iñigo Private Resort, Cagayan de Oro City"],
            ["lucide:user", "Speaker", "Carolina L. Saraos"],
            ["lucide:building-2", "Issued by", "SPC College of Computer Studies"]
          ]
        },
        images: [
          { src: "assets/images/Certificates/certificate6.jpg", label: "Certificate of Attendance — Building an IT Career in the Age of AI" }
        ]
      },
      {
        title: "Cybersecurity Awareness & Data Privacy",
        group: "certificates",
        subtitle: "Certificate of Attendance presented to Hanifa A. Indad",
        tags: [["Attendance", "tag-emerald"]],
        cert: {
          citation: "For active participation in the IT Assembly Seminar entitled \"Future: Cybersecurity Awareness, Data Privacy, and Digital Responsibility for Future IT Professionals\".",
          facts: [
            ["lucide:mic", "Event", "IT Assembly Seminar"],
            ["lucide:calendar", "Date", "August 20, 2026"],
            ["lucide:map-pin", "Venue", "Iñigo Private Resort, Cagayan de Oro City"],
            ["lucide:user", "Speaker", "Auron M. Pader"],
            ["lucide:building-2", "Issued by", "SPC College of Computer Studies"]
          ]
        },
        images: [
          { src: "assets/images/Certificates/certificate7.jpg", label: "Certificate of Attendance — Cybersecurity Awareness & Data Privacy" }
        ]
      },
      {
        title: "SCITE Third Year Representative",
        group: "certificates",
        subtitle: "Certificate of Appreciation presented to Hanifa A. Indad",
        tags: [["Appreciation", "tag-amber"], ["Leadership", "tag-indigo"]],
        cert: {
          citation: "For exemplary leadership, unwavering commitment, and outstanding service as the Third Year Representative of the Student Council of Information Technology Enthusiasts (SCITE). In grateful recognition of her invaluable contributions and steadfast dedication to the student community.",
          facts: [
            ["lucide:badge-check", "Role", "Third Year Representative"],
            ["lucide:users", "Organization", "Student Council of Information Technology Enthusiasts (SCITE)"],
            ["lucide:calendar-range", "Term", "Academic Year 2025–2026"],
            ["lucide:calendar", "Given", "August 20, 2026"],
            ["lucide:building-2", "Issued by", "SPC College of Computer Studies"]
          ]
        },
        images: [
          { src: "assets/images/Certificates/certificate8.jpg", label: "Certificate of Appreciation — SCITE Third Year Representative" }
        ]
      },
      {
        title: "Best in IoT Innovation Award",
        group: "certificates",
        subtitle: "Certificate of Recognition presented to Hanifa A. Indad",
        tags: [["Recognition", "tag-rose"], ["Award", "tag-amber"]],
        cert: {
          citation: "In recognition of demonstrating creativity, skill, successful integration and innovation in the field of Internet of Things (IoT).",
          facts: [
            ["lucide:trophy", "Award", "Best in IoT Innovation Award"],
            ["lucide:graduation-cap", "Program", "Bachelor of Science in Information Technology"],
            ["lucide:calendar-range", "Term", "2nd Semester, S.Y. 2025–2026"],
            ["lucide:calendar", "Awarded", "May 8, 2026, SPC New AVR, 3rd Floor"],
            ["lucide:user", "Instructor", "Carolina Lugma-Saraos, IoT Instructor"],
            ["lucide:building-2", "Issued by", "SPC College of Computer Studies"]
          ]
        },
        images: [
          { src: "assets/images/Certificates/certificate9.jpg", label: "Certificate of Recognition — Best in IoT Innovation Award" }
        ]
      },
      {
        title: "IT Project Expo",
        group: "certificates",
        subtitle: "Certificate of Recognition presented to Hanifa Indad",
        tags: [["Recognition", "tag-rose"]],
        cert: {
          citation: "In recognition of your valuable contribution and insightful presentation of your project. Your dedication and hard work are truly appreciated.",
          facts: [
            ["lucide:folder-code", "Project", "Python Games: Dragon Slater"],
            ["lucide:presentation", "Presented", "February 13, 2026, SPC Covered Court"],
            ["lucide:award", "Awarded", "February 14, 2026, Demiren Hotel, Cagayan de Oro City"],
            ["lucide:building-2", "Issued by", "SPC College of Computer Studies"]
          ]
        },
        images: [
          { src: "assets/images/Certificates/certificate1.jpg", label: "Certificate of Recognition — IT Project Expo" }
        ]
      },
      {
        title: "Code Your Finances",
        group: "certificates",
        subtitle: "Certificate of Attendance presented to Hanifa Indad",
        tags: [["Attendance", "tag-emerald"]],
        cert: {
          citation: "For active participation in the IT Assembly Seminar entitled \"Code Your Finances: Building Financial Health for Future IT Professionals\".",
          facts: [
            ["lucide:mic", "Event", "IT Assembly Seminar"],
            ["lucide:calendar", "Date", "February 14, 2026"],
            ["lucide:map-pin", "Venue", "Demiren Hotel, Cagayan de Oro City"],
            ["lucide:user", "Speaker", "Lieze May C. Belderol"],
            ["lucide:building-2", "Issued by", "SPC College of Computer Studies"]
          ]
        },
        images: [
          { src: "assets/images/Certificates/certificate4.jpg", label: "Certificate of Attendance — Code Your Finances" }
        ]
      },
      {
        title: "Fit to Code",
        group: "certificates",
        subtitle: "Certificate of Attendance presented to Hanifa Indad",
        tags: [["Attendance", "tag-emerald"]],
        cert: {
          citation: "For active participation in the IT Assembly Seminar entitled \"Fit to Code: The Role of Physical Health in IT Productivity and Career Longevity\".",
          facts: [
            ["lucide:mic", "Event", "IT Assembly Seminar"],
            ["lucide:calendar", "Date", "February 14, 2026"],
            ["lucide:map-pin", "Venue", "Demiren Hotel, Cagayan de Oro City"],
            ["lucide:user", "Speaker", "Mariel C. Soco"],
            ["lucide:building-2", "Issued by", "SPC College of Computer Studies"]
          ]
        },
        images: [
          { src: "assets/images/Certificates/certificate5.jpg", label: "Certificate of Attendance — Fit to Code" }
        ]
      },
      {
        title: "Digital Communication Netiquette",
        group: "certificates",
        subtitle: "Certificate of Participation presented to Hanifa A. Indad",
        tags: [["Participation", "tag-cyan"]],
        cert: {
          citation: "For active participation in the seminar on \"Digital Communication Netiquette\".",
          facts: [
            ["lucide:mic", "Event", "Seminar"],
            ["lucide:calendar", "Date", "October 27, 2023"],
            ["lucide:map-pin", "Venue", "Demiren Hotel, Cagayan de Oro City"],
            ["lucide:user", "Speaker", "Carolina L. Saraos"],
            ["lucide:building-2", "Issued by", "SPC College of Computer Studies"]
          ]
        },
        images: [
          { src: "assets/images/Certificates/certificate2.jpg", label: "Certificate of Participation — Digital Communication Netiquette" }
        ]
      },
      {
        title: "Cybersecurity in Navigating the Online World",
        group: "certificates",
        subtitle: "Certificate of Participation presented to Hanifa A. Indad",
        tags: [["Participation", "tag-cyan"]],
        cert: {
          citation: "For active participation in the seminar on \"Cybersecurity in Navigating the Online World\".",
          facts: [
            ["lucide:mic", "Event", "Seminar"],
            ["lucide:calendar", "Date", "October 27, 2023"],
            ["lucide:map-pin", "Venue", "Demiren Hotel, Cagayan de Oro City"],
            ["lucide:user", "Speaker", "Grachael Mae O. Cantila"],
            ["lucide:building-2", "Issued by", "SPC College of Computer Studies"]
          ]
        },
        images: [
          { src: "assets/images/Certificates/certificate3.jpg", label: "Certificate of Participation — Cybersecurity in Navigating the Online World" }
        ]
      }
    ];

    let currentProjectIndex = 0;

    function openLightbox(index) {
      currentProjectIndex = index;
      renderLightbox();
      document.getElementById('lightbox').classList.add('active');
      document.body.style.overflow = 'hidden';
    }

    function closeLightbox() {
      document.getElementById('lightboxMainVideo').pause();
      document.getElementById('lightbox').classList.remove('active');
      document.body.style.overflow = '';
    }

    function closeLightboxOutside(e) {
      if (e.target === document.getElementById('lightbox')) {
        closeLightbox();
      }
    }

    function navigateLightbox(direction, e) {
      e.stopPropagation();
      const list = groupIndexes();
      const pos = list.indexOf(currentProjectIndex);
      currentProjectIndex = list[(pos + direction + list.length) % list.length];
      renderLightbox();
    }

    // Browser build of the game (made with pygbag from projects/dragon-sliter/main.py)
    // pygbag treats "localhost" as its own dev server and breaks, so local testing goes through 127.0.0.1.
    const GAME_URL = (location.hostname === 'localhost' ? `http://127.0.0.1:${location.port}/` : '')
      + 'projects/dragon-sliter/build/web/index.html';

    function showGame(playing) {
      const box = document.getElementById('gameModalBox');
      const wrap = document.getElementById('gameFrameWrap');
      document.getElementById('gameIntro').style.display = playing ? 'none' : '';
      document.getElementById('gameFrameWrap').style.display = playing ? 'block' : 'none';
      box.style.maxWidth = playing ? '1100px' : '1200px';
      box.style.padding = playing ? '3.5rem 1rem 1rem' : ''; // '' falls back to the CSS padding
      // Create the game iframe on play and remove it on close. Removing it (instead of sending it to
      // about:blank) stops the game and its music without the game's "Leave site?" prompt.
      const old = document.getElementById('gameFrame');
      if (old) old.remove();
      if (playing) {
        const frame = document.createElement('iframe');
        frame.id = 'gameFrame';
        frame.title = 'Dragon Sliter game';
        frame.allow = 'autoplay; fullscreen';
        frame.style.cssText = 'width:100%;height:100%;border:0;';
        frame.src = GAME_URL;
        wrap.appendChild(frame);
        frame.focus();
      }
    }

    function launchDragonGame() {
      document.getElementById('gameVideo').pause();
      showGame(true);
    }

    // Swap the big media in the game modal (the video or a screenshot) and highlight the chosen thumbnail
    function showGameShot(thumb, file, alt) {
      const shot = document.getElementById('gameShot');
      const video = document.getElementById('gameVideo');
      const isVideo = file === 'video';
      video.style.display = isVideo ? '' : 'none';
      shot.style.display = isVideo ? 'none' : '';
      if (isVideo) {
        // Play with sound (the visitor just clicked); if the browser blocks that, play muted instead
        video.muted = false;
        video.play().catch(() => { video.muted = true; video.play().catch(() => {}); });
      } else {
        video.pause();
        shot.src = 'assets/images/dragon-sliter/' + file;
        shot.alt = alt;
      }
      document.querySelectorAll('.game-thumb').forEach(b => {
        const on = b === thumb;
        b.classList.toggle('opacity-60', !on);
        b.classList.toggle('border-white/40', on);
        b.classList.toggle('border-white/10', !on);
      });
    }

    // ==================== GAME MODAL ====================
    function openGameModal() {
      const modal = document.getElementById('gameModal');
      const box = document.getElementById('gameModalBox');
      modal.style.opacity = '1';
      modal.style.visibility = 'visible';
      box.style.transform = 'scale(1) translateY(0)';
      document.body.style.overflow = 'hidden';
      showGameShot(document.querySelector('.game-thumb'), 'video'); // start on the video
    }
    function closeGameModal() {
      document.getElementById('gameVideo').pause();
      const modal = document.getElementById('gameModal');
      const box = document.getElementById('gameModalBox');
      modal.style.opacity = '0';
      modal.style.visibility = 'hidden';
      box.style.transform = 'scale(0.92) translateY(20px)';
      document.body.style.overflow = '';
      showGame(false);
    }
    document.getElementById('gameModal').addEventListener('click', function(e) {
      if (e.target === this) closeGameModal();
    });
    document.addEventListener('keydown', function(e) {
      if (e.key === 'Escape' && document.getElementById('gameModal').style.visibility === 'visible') closeGameModal();
    });

    const esc = (t) => String(t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const initials = (name) => name.split(' ').map(w => w[0]).join('').slice(0, 2).toUpperCase();

    // Indexes of the items in the same section as the open one (projects or certificates)
    function groupIndexes() {
      const g = projects[currentProjectIndex].group;
      return projects.map((p, i) => p.group === g ? i : -1).filter(i => i >= 0);
    }

    // Certificate details: the citation and the facts from the certificate
    function certDetails(p) {
      const c = p.cert;
      return `
        <blockquote class="cert-quote">${esc(c.citation)}</blockquote>
        <dl class="cert-facts">${c.facts.map(([icon, k, v]) => `
          <div>
            <dt><iconify-icon icon="${icon}" width="14"></iconify-icon>${esc(k)}</dt>
            <dd>${esc(v)}</dd>
          </div>`).join('')}
        </dl>
        <a href="${p.images[0].src}" target="_blank" rel="noopener" class="cert-open">
          <iconify-icon icon="lucide:maximize-2" width="15"></iconify-icon> Open full size
        </a>`;
    }

    function renderLightbox() {
      const p = projects[currentProjectIndex];
      const list = groupIndexes();
      document.querySelector('.lightbox-main').classList.toggle('fit', p.group === 'certificates');
      document.getElementById('lightboxCounter').textContent = list.length > 1 ? `${list.indexOf(currentProjectIndex) + 1} / ${list.length}` : '';
      document.querySelectorAll('.lightbox-nav').forEach(b => b.style.display = list.length > 1 ? '' : 'none');

      // Right side: details
      const details = document.getElementById('lightboxDetails');
      details.animate([{ opacity: 0, transform: 'translateY(8px)' }, { opacity: 1, transform: 'none' }], { duration: 450, easing: 'cubic-bezier(0.16, 1, 0.3, 1)' });
      details.innerHTML = `
        <div class="flex items-center gap-2 mb-3">
          ${(p.tags || []).map(([t, c]) => `<span class="text-[10px] uppercase tracking-wider font-medium px-2 py-0.5 rounded-full ${c}">${esc(t)}</span>`).join('')}
        </div>
        <h3 class="lightbox-title">${esc(p.title)}</h3>
        <p class="lightbox-subtitle">${esc(p.subtitle)}</p>
        ${p.description ? `<p class="lightbox-desc">${esc(p.description)}</p>` : ''}
        ${p.cert ? certDetails(p) : ''}
        ${(p.trailers || []).map((t, i) => t.about ? `<p class="lightbox-desc" data-trailer="${i}">${esc(t.about)}</p>` : '').join('')}
        ${p.features ? `<ul class="space-y-2 mb-5" style="font-size:0.8rem;color:#a3a3a3;font-weight:300;line-height:1.5;">
          ${p.features.map(([icon, t]) => `<li class="flex gap-2"><iconify-icon icon="${icon}" width="16" style="color:#fb7185;flex-shrink:0;margin-top:1px;"></iconify-icon>${esc(t)}</li>`).join('')}
        </ul>` : ''}
        ${p.credits ? `<div class="mb-5">
          <p class="text-[10px] uppercase tracking-wider text-neutral-500 font-medium mb-2">Developed by</p>
          <div class="flex flex-wrap gap-2">${p.credits.map(n => `
            <span class="inline-flex items-center gap-2 bg-white/5 border border-white/10 rounded-full pl-1 pr-3 py-1">
              <span class="w-6 h-6 rounded-full flex items-center justify-center text-[10px] font-semibold" style="background:rgba(168,85,247,0.15);color:#c084fc;">${initials(n)}</span>
              <span class="text-xs text-neutral-300">${esc(n)}</span>
            </span>`).join('')}
          </div>
        </div>` : ''}
        <div class="flex flex-wrap gap-2 ${p.play || p.trailers ? 'mb-6' : ''}">
          ${(p.tech || []).map(t => `<span class="text-[10px] text-neutral-500 bg-white/5 px-2 py-1 rounded">${esc(t)}</span>`).join('')}
        </div>
        ${p.play ? `<button onclick="closeLightbox(); openGameModal();" class="inline-flex items-center gap-2 bg-white text-black text-sm font-medium px-7 py-3 rounded-full" style="box-shadow:0 0 30px rgba(251,113,133,0.2);">
          <iconify-icon icon="lucide:play" width="16"></iconify-icon> Play Game
        </button>` : ''}
        ${p.trailers ? `<div class="flex flex-wrap gap-3">${p.trailers.map((t, i) => `
          <button onclick="playTrailer(${i})" data-trailer="${i}" class="trailer-btn inline-flex items-center gap-2 bg-white text-black text-sm font-medium px-6 py-3 rounded-full">
            <iconify-icon icon="lucide:play" width="16"></iconify-icon> Watch ${esc(t.name)} trailer
          </button>${t.movie ? `
          <button onclick="playTrailer(${i}, true)" data-trailer="${i}" class="trailer-btn inline-flex items-center gap-2 border border-white/20 text-white text-sm font-medium px-6 py-3 rounded-full hover:bg-white/5">
            <iconify-icon icon="lucide:film" width="16"></iconify-icon> Watch full movie
          </button>` : ''}`).join('')}
        </div>` : ''}
      `;

      // Left side: thumbnails (only when there is more than one image)
      document.getElementById('lightboxThumbs').innerHTML = p.images.length > 1 ? p.images.map((img, i) => `
        <button class="lightbox-thumb" onclick="showLightboxImage(${i})" aria-label="${esc(img.label)}">
          <img src="${img.src}" alt="" loading="lazy" />
        </button>`).join('') : '';
      showLightboxImage(0);
    }

    // Show one screenshot big on the left and highlight its thumbnail
    function showLightboxImage(i) {
      const img = projects[currentProjectIndex].images[i];
      const main = document.getElementById('lightboxMainImg');
      const video = document.getElementById('lightboxMainVideo');
      video.pause();
      video.hidden = true;
      main.hidden = false;
      main.src = img.src;
      main.alt = img.label;
      main.animate([{ opacity: 0, transform: 'scale(0.985)' }, { opacity: 1, transform: 'none' }], { duration: 400, easing: 'cubic-bezier(0.16, 1, 0.3, 1)' });
      document.getElementById('lightboxCaption').textContent = img.label;
      document.querySelectorAll('.lightbox-thumb').forEach((b, j) => b.classList.toggle('active', j === i));
      // Only the trailer buttons and film description of the selected poster
      document.querySelectorAll('#lightboxDetails [data-trailer]').forEach(b => b.style.display = +b.dataset.trailer === img.trailer ? '' : 'none');
    }

    // Play a trailer in the big area on the left (click a thumbnail to go back to the posters)
    function playTrailer(i, full) {
      const t = projects[currentProjectIndex].trailers[i];
      const video = document.getElementById('lightboxMainVideo');
      document.getElementById('lightboxMainImg').hidden = true;
      video.hidden = false;
      video.poster = t.poster;
      video.src = full ? t.movie : t.src;
      const what = full ? 'Full movie' : 'Trailer';
      video.setAttribute('aria-label', `${t.name} ${what.toLowerCase()}`);
      video.play();
      document.getElementById('lightboxCaption').textContent = `${t.name} — ${what}`;
      document.querySelectorAll('.lightbox-thumb').forEach((b, j) => b.classList.toggle('active', projects[currentProjectIndex].images[j].trailer === i));
    }

    document.addEventListener('keydown', (e) => {
      if (!document.getElementById('lightbox').classList.contains('active')) return;
      if (e.key === 'Escape') closeLightbox();
      if (e.key === 'ArrowLeft') navigateLightbox(-1, e);
      if (e.key === 'ArrowRight') navigateLightbox(1, e);
    });

    // Typing and erasing effect on the hero headline (loops)
    (function () {
      const el = document.getElementById('heroType');
      if (!el) return;
      const text = "Hi, I'm Hanifa";
      const nameAt = text.indexOf('Hanifa'); // the name is typed in pink
      const show = (n) => {
        el.innerHTML = text.slice(0, Math.min(n, nameAt)) +
          (n > nameAt ? `<span class="hero-name-pink">${text.slice(nameAt, n)}</span>` : '');
      };
      if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return show(text.length);
      let i = 0, erasing = false;
      const step = () => {
        i += erasing ? -1 : 1;
        show(i);
        if (!erasing && i === text.length) { erasing = true; return setTimeout(step, 2200); } // pause when fully typed
        if (erasing && i === 0) { erasing = false; return setTimeout(step, 500); }           // pause when empty
        setTimeout(step, erasing ? 50 : 110);
      };
      setTimeout(step, 600);
    })();


// Card images that cycle through a project's screenshots every 4 seconds
if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
  document.querySelectorAll('.card-slides').forEach((wrap) => {
    const imgs = wrap.querySelectorAll('.project-img');
    let i = 0;
    setInterval(() => {
      imgs[i].classList.remove('is-on');
      i = (i + 1) % imgs.length;
      imgs[i].classList.add('is-on');
    }, 4000);
  });
}
