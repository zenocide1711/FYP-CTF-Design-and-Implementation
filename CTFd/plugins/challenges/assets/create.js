CTFd.plugin.run((_CTFd) => {
    const $ = _CTFd.lib.$
    const md = _CTFd.lib.markdown()

    const points = { easy: 100, medium: 200, hard: 300 }
    const setChallengeValue = () => {
        const difficulty = $('.chal-difficulty').val()
        $('.chal-value').val(points[difficulty] || points.medium)
    }

    $(document).on('change', '.chal-difficulty', setChallengeValue)
    setChallengeValue()
})
